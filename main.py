from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

import cv2


DEFAULT_FPS = 25.0
WINDOW_NAME = "RTSP Preview"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Preview and record an RTSP stream to an MP4 file."
    )
    parser.add_argument("rtsp_url", help="RTSP stream URL.")
    parser.add_argument(
        "--output",
        type=Path,
        help="Optional MP4 output path. Defaults to a timestamped file in the current directory.",
    )
    parser.add_argument(
        "--fps",
        type=float,
        default=None,
        help="Optional FPS override. Uses the stream FPS when available, otherwise falls back to 25.",
    )
    parser.add_argument(
        "--window-title",
        default=WINDOW_NAME,
        help="Preview window title.",
    )
    return parser.parse_args()


def build_output_path(path: Path | None) -> Path:
    if path is not None:
        output_path = path
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = Path.cwd() / f"recording_{timestamp}.mp4"

    output_path = output_path.expanduser().resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if output_path.suffix.lower() != ".mp4":
        raise ValueError(f"Output file must use the .mp4 extension: {output_path}")

    return output_path


def resolve_fps(capture: cv2.VideoCapture, fps_override: float | None) -> float:
    if fps_override is not None:
        if fps_override <= 0:
            raise ValueError("--fps must be greater than 0.")
        return fps_override

    fps = capture.get(cv2.CAP_PROP_FPS)
    if fps and fps > 0:
        return fps

    return DEFAULT_FPS


def create_writer(output_path: Path, frame_width: int, frame_height: int, fps: float) -> cv2.VideoWriter:
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    writer = cv2.VideoWriter(str(output_path), fourcc, fps, (frame_width, frame_height))
    if not writer.isOpened():
        raise RuntimeError(
            f"Failed to open video writer for output file: {output_path}"
        )
    return writer


def main() -> int:
    args = parse_args()
    output_path = build_output_path(args.output)
    source_path = Path(args.rtsp_url).expanduser()
    source_is_file = source_path.exists()

    capture = cv2.VideoCapture(args.rtsp_url)
    if not capture.isOpened():
        raise RuntimeError(f"Failed to open RTSP stream: {args.rtsp_url}")

    window_title = args.window_title
    writer: cv2.VideoWriter | None = None

    try:
        ok, frame = capture.read()
        if not ok or frame is None:
            raise RuntimeError("Failed to read the first frame from the RTSP stream.")

        frame_height, frame_width = frame.shape[:2]
        fps = resolve_fps(capture, args.fps)
        writer = create_writer(output_path, frame_width, frame_height, fps)

        cv2.namedWindow(window_title, cv2.WINDOW_NORMAL)

        while True:
            writer.write(frame)
            cv2.imshow(window_title, frame)

            key = cv2.waitKey(1) & 0xFF
            if key == 27:
                break

            if cv2.getWindowProperty(window_title, cv2.WND_PROP_VISIBLE) < 1:
                break

            ok, frame = capture.read()
            if not ok or frame is None:
                if source_is_file:
                    break
                raise RuntimeError("Failed while reading frames from the RTSP stream.")

    finally:
        capture.release()
        if writer is not None:
            writer.release()
        cv2.destroyAllWindows()

    print(f"Saved recording to: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
