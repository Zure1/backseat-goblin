# Backseat Goblin

A local web app for reviewing gameplay with GPT-6.3 Astra. Pick a recording, describe what you want to improve, and jump back to decisions in the original footage. Each note includes the evidence, an alternative action and the tradeoff behind it.

**Early release.** Tested with generated media and simulated API responses. Real gameplay quality and live API compatibility still need validation. Start with a short clip. This version uses a separately billed OpenAI API key with access to GPT-6.3 Astra and video understanding. ChatGPT and Claude subscription logins are unsupported.

## Run locally

Install Python 3.10+ and [FFmpeg](https://ffmpeg.org/download.html) with ffprobe and libx264 on your PATH. Clone the repository and enter it.

    git clone https://github.com/Zure1/backseat-goblin.git
    cd backseat-goblin
    python -m venv .venv

On Windows in PowerShell, run the following. Paste your [OpenAI key](https://platform.openai.com/api-keys) at the masked prompt.

    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    $env:OPENAI_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'OpenAI API key' -AsSecureString)).Password
    .\.venv\Scripts\python.exe coach.py

On macOS or Linux use Bash, substituting python3 above if necessary.

    .venv/bin/python -m pip install -r requirements.txt
    read -rsp 'OpenAI API key ' OPENAI_API_KEY
    export OPENAI_API_KEY
    .venv/bin/python coach.py

Open [127.0.0.1:8765](http://127.0.0.1:8765). Keep the terminal open. Stop with Ctrl+C and close the shell to clear the session key.

1. Drop a trusted MP4, MOV, WebM or MKV onto the page, or browse to a recording in the optional input/ folder. Nothing is scanned automatically. Use H.264 MP4 for reliable browser playback.
2. Select THE FINALS, Other FPS or Any game. Include the game name, mode, role and rank. Try asking “Which fights pulled me away from the cashout, and when should I have rotated?”
3. Choose whether to include audio. All audio tracks are mixed together when enabled, including separate microphone and team chat tracks. Disable audio for silent recordings.
4. Start the paid review. Keep the tab open. Click a timestamp to replay it, then download Markdown or HTML before refreshing. Exports contain text only. If your browser cannot decode the video, use the timestamps in an external player.

## What gets sent

The server listens on loopback only. Keep it private. The browser copies the source into local temporary storage on review. Allow space for the recording plus roughly 300 MB. FFmpeg creates one MP4 at a time, up to 1600 × 900 and 30 fps. The app sends each clip, your context, the selected profile and the prior practice focus to OpenAI. Only upload footage and voices you have permission to share.

A 15-minute recording uses five analysis requests. A 90-minute recording uses 30. Each covers three minutes plus up to ten seconds of prior context. [Costs](https://developers.openai.com/api/docs/guides/tools-video-understanding#estimate-cost) depend on frames and audio read, reasoning and generated text. There is no built-in spending cap. Closing the tab may leave an in-flight request running.

The app requests store=false and asks OpenAI to delete each uploaded file after use. A crash or interrupted connection can leave files behind. Check your OpenAI Files after interruption or a deletion warning. See [OpenAI data controls](https://developers.openai.com/api/docs/guides/your-data). Temporary local copies are normally removed after processing. Keep keys out of files. Recordings and exports are ignored by Git by default.

## How to interpret a review

[Video understanding](https://developers.openai.com/api/docs/guides/tools-video-understanding) lets Astra choose which parts to inspect. The prompt asks for a full pass at two frames per second and closer inspection around critical moments. The app checks for returned frames and, when enabled, audio in every clip. This verifies some evidence from each requested channel. It cannot guarantee complete coverage, accurate sound attribution, or exact timing. Verify advice against the replay, particularly fast fights, ambiguous HUD cues and patch-specific mechanics.

Each window can return up to four decisions and a practice focus. If a clip fails, export the earlier results before retrying. Restarting repeats paid calls. There is no automatic resume.

## Development

Edit the plain-text coaching instructions in profiles/ to tune the analysis. Run the tests with the virtual environment Python:

    python -m unittest -v

Tests require FFmpeg. They use no API credits. Contributions should use synthetic fixtures and exclude real recordings, personal data and keys.

[MIT license](LICENSE)
