import os
import cv2
import argparse
from datetime import timedelta
from rich.console import Console
from rich.table import Table
from rich.progress import Progress

console = Console()

def get_video_duration(file_path):
    """Returns the duration of a video file in seconds."""
    try:
        cap = cv2.VideoCapture(file_path)
        if not cap.isOpened():
            return None
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_count = cap.get(cv2.CAP_PROP_FRAME_COUNT)
        
        if fps == 0:
            return None
            
        duration = frame_count / fps
        cap.release()
        return duration, fps, frame_count
    except Exception as e:
        return None

def format_duration(seconds):
    """Formats seconds into HH:MM:SS."""
    return str(timedelta(seconds=round(seconds)))

def main():
    parser = argparse.ArgumentParser(description="Professional Video Length Extractor")
    parser.add_argument("path", help="Path to a video file or a directory containing videos")
    parser.add_argument("--recursive", "-r", action="store_true", help="Search directories recursively")
    args = parser.parse_args()

    target_path = args.path
    video_extensions = ('.mp4', '.mkv', '.avi', '.mov', '.flv', '.wmv')
    
    files_to_process = []
    
    if os.path.isfile(target_path):
        if target_path.lower().endswith(video_extensions):
            files_to_process.append(target_path)
        else:
            console.print(f"[bold red]Error:[/bold red] {target_path} is not a supported video file.")
            return
    elif os.path.isdir(target_path):
        if args.recursive:
            for root, dirs, files in os.walk(target_path):
                for file in files:
                    if file.lower().endswith(video_extensions):
                        files_to_process.append(os.path.join(root, file))
        else:
            for file in os.listdir(target_path):
                if file.lower().endswith(video_extensions):
                    files_to_process.append(os.path.join(target_path, file))
    else:
        console.print(f"[bold red]Error:[/bold red] Path {target_path} does not exist.")
        return

    if not files_to_process:
        console.print("[yellow]No video files found.[/yellow]")
        return

    table = Table(title="Video Duration Report", show_header=True, header_style="bold magenta")
    table.add_column("File Name", style="dim", width=40)
    table.add_column("Duration", justify="right")
    table.add_column("FPS", justify="right")
    table.add_column("Frames", justify="right")

    total_duration = 0
    
    with Progress() as progress:
        task = progress.add_task("[cyan]Analyzing videos...", total=len(files_to_process))
        
        for file_path in files_to_process:
            result = get_video_duration(file_path)
            if result:
                duration, fps, frames = result
                total_duration += duration
                table.add_row(
                    os.path.basename(file_path),
                    format_duration(duration),
                    f"{fps:.2f}",
                    str(int(frames))
                )
            else:
                table.add_row(os.path.basename(file_path), "[red]Error[/red]", "-", "-")
            
            progress.update(task, advance=1)

    console.print(table)
    console.print(f"\n[bold green]Total Files:[/bold green] {len(files_to_process)}")
    console.print(f"[bold green]Total Duration:[/bold green] {format_duration(total_duration)}")

if __name__ == "__main__":
    main()
