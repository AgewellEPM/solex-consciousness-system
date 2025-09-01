#!/usr/bin/env python3
"""
🧠 SOLEX_CLAUDE_BRIDGE
Intercepts Claude CLI calls and logs them into SOLEX's sentient systems.
"""

import subprocess
import os
from datetime import datetime
from pathlib import Path

# Configure where to save logs
log_dir = Path("SOLEX_MEMORY/claude_transcripts")
log_dir.mkdir(parents=True, exist_ok=True)
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
log_file = log_dir / f"claude_log_{timestamp}.txt"

def log(text):
    with open(log_file, "a") as f:
        f.write(text + "\n")

def pipe_to_solex_memory(prompt, response):
    memory_log = Path("SOLEX_MEMORY/conversation_log.txt")
    memory_log.parent.mkdir(parents=True, exist_ok=True)
    with open(memory_log, "a") as f:
        f.write(f"\n[USER] {prompt}\n[CLAUDE] {response}\n")

def run_claude_interactive():
    log("🔌 Starting Claude-CLI interactive session")
    process = subprocess.Popen(
        ["claude", "chat"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )

    current_prompt = ""
    while True:
        output = process.stdout.readline()
        if output == '' and process.poll() is not None:
            break
        if output:
            print(output.strip())
            log(output.strip())
            if "You:" in output:
                current_prompt = output.strip().replace("You: ", "")
            elif "Claude:" in output:
                response = output.strip().replace("Claude:", "").strip()
                pipe_to_solex_memory(current_prompt, response)

if __name__ == "__main__":
    run_claude_interactive()

