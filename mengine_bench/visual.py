"""Headless Chromium for a task's HTML deliverable: the page checks at grading and the judge's screenshot.

Grading runs the page once (#82): text checks alone gave c=1 to a page that throws on load. A contributor
without a browser or the CDN loses nothing: the page checks are left out and the run says so. The judge sees
screenshots for the rendered-look part of its rubric; a blank page scores low there.
"""

from __future__ import annotations

import base64
import contextlib
import functools
import io
import json
import os
import platform
import shutil
import socket
import subprocess
import tempfile
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import IO, TYPE_CHECKING

import psutil
from PIL import Image, ImageChops

from mengine_bench.core import CheckResult, saw
from mengine_bench.redact import PathScope, local_names, redact_paths, redact_text
from mengine_bench.runner.process import kill_tree

if TYPE_CHECKING:
    from mengine_bench.play import CdpSession

RENDERED = "rendered"
NO_BROWSER = "no browser"
RENDER_FAILED = "render failed"
# Chromium-family executables share the --headless/--screenshot flags.
BROWSER_NAMES = ("msedge", "microsoft-edge", "microsoft-edge-stable", "chrome", "google-chrome",
                 "google-chrome-stable", "chromium", "chromium-browser")
RENDER_TIMEOUT_S = 120
# Edge's launcher exits before its helpers release the profile cache.
BROWSER_EXIT_WAIT_S = 5.0
PROFILE_REMOVE_ATTEMPTS = 10
PROFILE_REMOVE_DELAY_S = 0.5
STDERR_REASON_LINES = 8
STDERR_REASON_LINE_CHARS = 300
# SwiftShader keeps WebGL scenes rendering on GPU-less hosts; the virtual
# time budget lets animation loops and fonts settle before the capture.
# Contributors' pages run on the maintainer's machine (#23 review): only the pinned
# three.js CDN and Google Fonts resolve; a file:// page cannot read other local
# files in Chromium by default.
RENDER_HOST_RULES = ("--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE cdn.jsdelivr.net, "
                     "EXCLUDE fonts.googleapis.com, EXCLUDE fonts.gstatic.com")
_HEADLESS_FLAGS = ("--headless=new", "--no-first-run", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
                   "--hide-scrollbars", "--window-size=1440,900")
DEFAULT_BUDGET_MS = 8000
# Containers have a tiny /dev/shm and no GPU; headless Chrome on Ubuntu
# failed to screenshot without these.
_LINUX_FLAGS = ("--disable-dev-shm-usage", "--disable-gpu")
CONSOLE_LOG_FLAG = "--enable-logging=stderr"
SCRIPT_ERROR_CHECK = "page runs without script errors"
DRAWS_CHECK = "page draws something (screenshot not blank)"
# Measured on Edge at 1440x900 (#82): an empty page 5,850 bytes, one h1 8,616, the plain reference scene 31,253,
# and the smallest of 46 published pages 55,611.
BLANK_PAGE_MAX_BYTES = 12_000
COMPOSITION_CHECK = "blue-layout similarity to the print"
# #164: the print a page must recompose, by task id; the rest of the visual tasks have no print to match.
COMPOSITION_PRINTS = {"3d-print-homage": Path(__file__).resolve().parent / "assets" / "prints" / "great-wave.jpg"}
# #164 calibration on the 15 judged renders of bench 2.2-2.4 (8 s frame; the 1 s and 4 s frames move it by <= 0.10):
# the judge reference scores 0.563 and the task's gold scene 0.561; every render the judge gave rendered <= 13/30
# scores <= 0.345 (the two audited ones 0.327 and 0.319), every one it gave >= 14 scores >= 0.438 except two
# without a curl (a wave-less hump, r18, 0.305; a blue disc, r14, 0.311). 0.40 sits in that gap; a blank page
# scores 0, a flat blue one 0.17.
# #185 (2.6): on the 18 published renders no cutoff separates judge >= 65 from judge <= 55 (a 73 at 0.305, a 62 at
# 0.574), so the similarity is a note the judge's rendered criterion carries, never a scored check.
COMPOSITION_MIN = 0.40
COMPOSITION_SIZE = (240, 150)
COMPOSITION_GRID = (4, 3)
THREE_CDN_HOST = "cdn.jsdelivr.net"
CDN_TIMEOUT_S = 5.0


def browser_install_candidates(system: str | None = None, env: Mapping[str, str] | None = None) -> list[Path]:
    """Standard Edge/Chrome/Chromium install paths, for hosts where they are not on PATH."""
    system = system or platform.system()
    env = os.environ if env is None else env
    if system == "Windows":
        bases = [env[key] for key in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA") if env.get(key)]
        apps = (("Microsoft", "Edge", "Application", "msedge.exe"), ("Google", "Chrome", "Application", "chrome.exe"),
                ("Chromium", "Application", "chrome.exe"))
        return [Path(base, *app) for app in apps for base in bases]
    if system == "Darwin":
        return [Path(f"/Applications/{app}.app/Contents/MacOS/{app}")
                for app in ("Microsoft Edge", "Google Chrome", "Chromium")]
    return [Path(path) for path in ("/opt/microsoft/msedge/msedge", "/opt/google/chrome/chrome",
                                    "/usr/bin/chromium", "/usr/bin/chromium-browser", "/snap/bin/chromium")]


def find_browser() -> str | None:
    """MENGINE_BENCH_BROWSER, then PATH, then the standard install locations."""
    override = os.environ.get("MENGINE_BENCH_BROWSER")
    if override:
        return override
    for name in BROWSER_NAMES:
        found = shutil.which(name)
        if found:
            return found
    for candidate in browser_install_candidates():
        if candidate.is_file():
            return str(candidate)
    return None


def headless_browser_flags(system: str, is_root: bool, budget_ms: int = DEFAULT_BUDGET_MS) -> list[str]:
    """Chromium flags for one OS, without the per-call profile, screenshot and URL."""
    flags = [*_HEADLESS_FLAGS, f"--virtual-time-budget={budget_ms}", RENDER_HOST_RULES]
    if system != "Linux":
        return flags
    flags.extend(_LINUX_FLAGS)
    # Chrome refuses to start as root with the sandbox; desktops keep it.
    if is_root:
        flags.append("--no-sandbox")
    return flags


def _running_as_root() -> bool:
    geteuid = getattr(os, "geteuid", None)
    return geteuid is not None and geteuid() == 0


def is_render_failure(status: str) -> bool:
    return status == RENDER_FAILED or status.startswith(RENDER_FAILED + ":")


def render_headless(html: Path, png: Path, budget_ms: int = DEFAULT_BUDGET_MS,
                    browser_argv: Sequence[str] | None = None, console: list[str] | None = None, query: str = "") -> str:
    """Screenshot `html` at 1440x900 after `budget_ms` of page time; returns RENDERED, NO_BROWSER or a RENDER_FAILED reason.

    A failure reads "render failed: <cause>" so the run log explains itself.
    `browser_argv` replaces the discovered browser executable (tests use a fake).
    `console`, when given, receives the browser's log lines.
    `query` ("?word=saudade") opens the page in a state its brief asks for (#184).
    """
    if not html.is_file():
        return f"{RENDER_FAILED}: no html file {html.name}"
    if browser_argv is None:
        browser = find_browser()
        if browser is None:
            return NO_BROWSER
        browser_argv = [browser]
    png.parent.mkdir(parents=True, exist_ok=True)
    # The profile lives in system temp, never in the workspace: a browser
    # helper still holding its cache made archiving the workspace fail.
    profile = Path(tempfile.mkdtemp(prefix="mengine-bench-browser-"))
    try:
        return _screenshot(list(browser_argv), profile, html, png, budget_ms, console, query)
    finally:
        _stop_profile_processes(profile)
        _remove_profile(profile)


def _screenshot(browser_argv: list[str], profile: Path, html: Path, png: Path, budget_ms: int,
                console: list[str] | None, query: str = "") -> str:
    flags = headless_browser_flags(platform.system(), _running_as_root(), budget_ms)
    logging = [CONSOLE_LOG_FLAG] if console is not None else []
    argv = [*browser_argv, *flags, *logging, f"--user-data-dir={profile}", f"--screenshot={png.resolve()}",
            html.resolve().as_uri() + query]
    # stderr goes to a file, not a pipe: orphaned helpers inherit the handle
    # and a pipe would never reach EOF while they live.
    with tempfile.TemporaryFile() as stderr_log:
        try:
            proc = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=stderr_log)
        except OSError as exc:
            return f"{RENDER_FAILED}: cannot start browser: {type(exc).__name__}"
        try:
            returncode = proc.wait(timeout=RENDER_TIMEOUT_S)
        except subprocess.TimeoutExpired:
            kill_tree(proc.pid)
            proc.wait()
            return _failure_reason(f"timeout after {RENDER_TIMEOUT_S}s", stderr_log, profile, html)
        if returncode:
            return _failure_reason(f"exit code {returncode}", stderr_log, profile, html)
        if not png.is_file():
            return _failure_reason("exit code 0 but no screenshot", stderr_log, profile, html)
        if console is not None:
            stderr_log.seek(0)
            console.extend(stderr_log.read().decode("utf-8", errors="replace").splitlines())
    return RENDERED


@dataclass(frozen=True)
class PageProbe:
    """One run of a page: its script errors, screenshot and visible canvas output."""

    status: str
    errors: tuple[str, ...] = ()
    png_bytes: int = 0
    # #164: the screenshot itself, for the composition check; left out of ==, a run is compared by what it says.
    png: bytes = field(default=b"", repr=False, compare=False)
    canvas_draws: bool | None = None


def probe_page(html: Path, browser_argv: Sequence[str] | None = None) -> PageProbe:
    from mengine_bench.play import CdpError, CdpSession, CdpSocket, _devtools_port, _page_socket_url

    if not html.is_file():
        return PageProbe(f"{RENDER_FAILED}: no html file {html.name}")
    if browser_argv is None:
        browser = find_browser()
        if browser is None:
            return PageProbe(NO_BROWSER)
        browser_argv = [browser]
    profile = Path(tempfile.mkdtemp(prefix="mengine-bench-browser-"))
    # #327: Chromium's stderr labels console.log, console.warn and console.error as INFO.
    flags = [flag for flag in headless_browser_flags(platform.system(), _running_as_root())
             if not flag.startswith("--virtual-time-budget=")]
    argv = [*browser_argv, *flags, "--remote-debugging-port=0", f"--user-data-dir={profile}", "about:blank"]
    proc = None
    sock = None
    try:
        proc = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        sock = CdpSocket(_page_socket_url(_devtools_port(profile, proc)))
        session = CdpSession(sock)
        session.call("Page.enable")
        session.call("Runtime.enable")
        session.call("Emulation.setDeviceMetricsOverride", width=1440, height=900, deviceScaleFactor=1, mobile=False)
        frame = session.call("Page.navigate", url=html.resolve().as_uri())["frameId"]
        session.call("Emulation.setVirtualTimePolicy", policy="pauseIfNetworkFetchesPending", budget=DEFAULT_BUDGET_MS)
        deadline = time.monotonic() + RENDER_TIMEOUT_S
        budget_expired = any(event["method"] == "Emulation.virtualTimeBudgetExpired" for event in session.events)
        while not budget_expired:
            if time.monotonic() >= deadline:
                return PageProbe(f"{RENDER_FAILED}: virtual time budget did not finish within {RENDER_TIMEOUT_S}s")
            event = json.loads(sock.recv_text())
            if event.get("method") == "Emulation.virtualTimeBudgetExpired":
                break
            if "method" in event:
                session.events.append(event)
        shot = base64.b64decode(session.call("Page.captureScreenshot", format="png")["data"])
        errors = page_errors(session.events, frame)
        canvas_draws = _canvas_draws(session, frame, shot)
        return PageProbe(RENDERED, errors, len(shot), shot, canvas_draws)
    except (CdpError, OSError, ValueError) as error:
        return PageProbe(f"{RENDER_FAILED}: {type(error).__name__}")
    finally:
        if sock is not None:
            with contextlib.suppress(CdpError, OSError, ValueError):
                CdpSession(sock).call("Browser.close")
            sock.close()
        if proc is not None:
            with contextlib.suppress(subprocess.TimeoutExpired):
                proc.wait(timeout=BROWSER_EXIT_WAIT_S)
        _stop_profile_processes(profile)
        if proc is not None and proc.poll() is None:
            kill_tree(proc.pid)
            proc.wait()
        _remove_profile(profile)


def page_errors(events: Sequence[Mapping[str, object]], frame: str) -> tuple[str, ...]:
    """Uncaught exceptions and console errors from the page's own script context."""
    from mengine_bench.play import _exception_text

    contexts = set()
    errors = []
    for event in events:
        params = event.get("params")
        if not isinstance(params, dict):
            continue
        method = event["method"]
        if method == "Runtime.executionContextCreated":
            context = params["context"]
            info = context.get("auxData", {})
            if info.get("isDefault") and info.get("frameId") == frame and context["origin"].startswith("file:"):
                contexts.add(context["id"])
        elif method == "Runtime.consoleAPICalled" and params.get("type") == "error":
            if params.get("executionContextId") in contexts:
                errors.append(" ".join(str(arg.get("value", arg.get("description", arg["type"])))
                                       for arg in params["args"]) or "console.error()")
        elif method == "Runtime.exceptionThrown":
            if params["exceptionDetails"].get("executionContextId") in contexts:
                errors.append(_exception_text(event))
    return tuple(errors)


def _canvas_draws(session: CdpSession, frame: str, shot: bytes) -> bool | None:
    # #327: compare against the same page with empty canvas backing stores, preserving CSS and HTML overlays.
    # Reading WebGL backing pixels after presentation can return a cleared buffer, so use the compositor.
    world = session.call("Page.createIsolatedWorld", frameId=frame)["executionContextId"]
    empty = session.call("Runtime.evaluate", contextId=world, returnByValue=True, expression="""(() => {
        const canvases = Array.from(document.querySelectorAll('canvas'));
        const boxes = canvases.map(canvas => {
            const {left, top, right, bottom} = canvas.getBoundingClientRect();
            return [Math.floor(left), Math.floor(top), Math.ceil(right), Math.ceil(bottom)];
        });
        for (const canvas of canvases) canvas.replaceWith(canvas.cloneNode(true));
        return boxes;
    })()""")
    boxes = empty["result"]["value"]
    if not boxes:
        return None
    backdrop = base64.b64decode(session.call("Page.captureScreenshot", format="png")["data"])
    with Image.open(io.BytesIO(shot)) as rendered, Image.open(io.BytesIO(backdrop)) as blank:
        difference = ImageChops.difference(rendered.convert("RGB"), blank.convert("RGB"))
        for left, top, right, bottom in boxes:
            left, top = max(0, left), max(0, top)
            right, bottom = min(difference.width, right), min(difference.height, bottom)
            if left < right and top < bottom and difference.crop((left, top, right, bottom)).getbbox():
                return True
    return False


def _blue_layout(image: Image.Image) -> list[float]:
    """Share of print-blue pixels per cell of a coarse grid, row by row (#164).

    Blue is the print's own signal: the wave, the swells and Fuji are blue, the sky and the foam are not, so where
    the blue sits is where the composition sits. Hue-only, so a lighter or darker scene keeps its layout.
    """
    width, height = COMPOSITION_SIZE
    columns, rows = COMPOSITION_GRID
    pixels = list(image.convert("RGB").resize(COMPOSITION_SIZE, Image.BILINEAR).get_flattened_data())
    cell_w, cell_h = width // columns, height // rows
    counts = [0] * (columns * rows)
    for index, (red, green, blue) in enumerate(pixels):
        if blue > red + 35 and blue >= green:
            y, x = divmod(index, width)
            counts[(y // cell_h) * columns + x // cell_w] += 1
    return [count / (cell_w * cell_h) for count in counts]


@functools.lru_cache(maxsize=4)
def _print_layout(print_path: Path) -> tuple[float, ...]:
    with Image.open(print_path) as image:
        return tuple(_blue_layout(image))


def composition_similarity(png: bytes, print_path: Path) -> float:
    """Weighted Jaccard of the screenshot's blue layout and the print's: 1.0 is the print, 0.0 no shared blue (#164).

    Not 1 - mean gap: the print is mostly paper, so a blank cream page scored 0.83 against it.
    """
    with Image.open(io.BytesIO(png)) as image:
        shot = _blue_layout(image)
    target = _print_layout(print_path)
    pairs = list(zip(shot, target, strict=True))
    union = sum(max(pair) for pair in pairs)
    return sum(min(pair) for pair in pairs) / union if union else 0.0


def three_cdn_reachable() -> bool:
    try:
        with socket.create_connection((THREE_CDN_HOST, 443), timeout=CDN_TIMEOUT_S):
            return True
    except OSError:
        return False


def add_page_checks(result: CheckResult, html: Path, probe: Callable[[Path], PageProbe] = probe_page,
                    cdn_reachable: Callable[[], bool] = three_cdn_reachable, composition: Path | None = None) -> None:
    """Run the page once and add two checks; what the machine cannot do is a note, never a lost point.

    `composition`, a print the page recomposes (COMPOSITION_PRINTS), adds a third check on the same screenshot.
    """
    if not html.is_file():
        return
    try:
        page = probe(html)
    except (OSError, psutil.Error, subprocess.SubprocessError) as error:
        result.notes.append(f"page not run: {type(error).__name__}")
        return
    if page.status != RENDERED:
        result.notes.append(f"page not run: {page.status}")
        return
    if page.canvas_draws is None:
        blank = page.png_bytes <= BLANK_PAGE_MAX_BYTES
        detail = f"the screenshot has {page.png_bytes} bytes, a blank page has about 5850"
    else:
        blank = not page.canvas_draws
        detail = "canvas pixels match the page background" if blank else ""
    if page.canvas_draws is None and blank and not page.errors and not cdn_reachable():
        result.notes.append(f"page not run: the {THREE_CDN_HOST} CDN is out of reach")
        return
    result.add(SCRIPT_ERROR_CHECK, not page.errors, " | ".join(page.errors[:2]))
    result.add(DRAWS_CHECK, not blank, detail)
    if composition is None or not page.png:
        return
    # #164: token and palette checks gave 100% to a spire and to a pillar that the judge found unrecognisable.
    # #185: measured on 18 published renders the cutoff crosses the judge both ways, so it is a note, not a point.
    similarity = round(composition_similarity(page.png, composition), 3)
    result.notes.append(f"{COMPOSITION_CHECK}: {similarity} against {composition.name} on a "
                        f"{COMPOSITION_GRID[0]}x{COMPOSITION_GRID[1]} grid ({COMPOSITION_MIN} once scored; a note since 2.6)")


def dump_page_dom(html: Path, query: str, browser_argv: Sequence[str] | None = None) -> tuple[str, str]:
    """The DOM of `html?query` once the page settled: (RENDERED, dom), or (NO_BROWSER or a failure reason, "")."""
    if browser_argv is None:
        browser = find_browser()
        if browser is None:
            return NO_BROWSER, ""
        browser_argv = [browser]
    try:
        return _dump_dom(list(browser_argv), f"{html.resolve().as_uri()}?{query}")
    except (OSError, psutil.Error, subprocess.SubprocessError) as error:
        return f"{RENDER_FAILED}: {type(error).__name__}", ""


def _dump_dom(browser_argv: list[str], url: str) -> tuple[str, str]:
    profile = Path(tempfile.mkdtemp(prefix="mengine-bench-browser-"))
    flags = headless_browser_flags(platform.system(), _running_as_root())
    argv = [*browser_argv, *flags, f"--user-data-dir={profile}", "--dump-dom", url]
    try:
        # A file, not a pipe, as in _screenshot: orphaned helpers inherit the handle.
        with tempfile.TemporaryFile() as out:
            proc = subprocess.Popen(argv, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.DEVNULL)
            try:
                returncode = proc.wait(timeout=RENDER_TIMEOUT_S)
            except subprocess.TimeoutExpired:
                kill_tree(proc.pid)
                proc.wait()
                return f"{RENDER_FAILED}: timeout after {RENDER_TIMEOUT_S}s", ""
            out.seek(0)
            dom = out.read().decode("utf-8", errors="replace")
    finally:
        _stop_profile_processes(profile)
        _remove_profile(profile)
    if returncode or not dom.strip():
        return f"{RENDER_FAILED}: exit code {returncode} with {len(dom)} chars of DOM", ""
    return RENDERED, dom


def _failure_reason(cause: str, stderr_log: IO[bytes], profile: Path, html: Path) -> str:
    stderr_log.seek(0)
    lines = stderr_log.read().decode("utf-8", errors="replace").split("\n")
    head = [line.strip()[:STDERR_REASON_LINE_CHARS] for line in lines if line.strip()][:STDERR_REASON_LINES]
    scope = PathScope(workdirs=(profile, html.parent), names=local_names())
    stderr_text = redact_paths(redact_text(" | ".join(head)), scope)
    return f"{RENDER_FAILED}: {cause}; stderr: {stderr_text or '(empty)'}"


def _profile_processes(profile: Path) -> list[psutil.Process]:
    # Helpers outlive the launcher and are orphaned, so they are found by the
    # profile path on their command line, not by walking the launcher's tree.
    marker = str(profile)
    found = []
    for candidate in psutil.process_iter(["cmdline"]):
        try:
            cmdline = candidate.info["cmdline"] or []
        except (psutil.Error, KeyError):
            continue
        if any(marker in part for part in cmdline):
            found.append(candidate)
    return found


def _stop_profile_processes(profile: Path) -> None:
    lingering = _profile_processes(profile)
    if not lingering:
        return
    _gone, alive = psutil.wait_procs(lingering, timeout=BROWSER_EXIT_WAIT_S)
    for survivor in alive:
        kill_tree(survivor.pid)


def _remove_profile(profile: Path) -> None:
    # Windows releases file handles a moment after the process dies; a profile
    # that still resists stays in temp rather than failing the task.
    for _attempt in range(PROFILE_REMOVE_ATTEMPTS):
        shutil.rmtree(profile, ignore_errors=True)
        if not profile.exists():
            return
        time.sleep(PROFILE_REMOVE_DELAY_S)
