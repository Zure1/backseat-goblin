# Backseat Goblin

A local web app for reviewing gameplay with GPT-6.3 Astra. Pick a recording, describe what you want to improve, and jump back to decisions in the original footage. Each note includes the evidence, an alternative action and the tradeoff behind it.

**Drop a VOD and click Analyze.** Automatic mode uses your existing ChatGPT sign-in through Codex CLI. Feedback appears on the timeline as each section finishes. No prompt copying, report import or API key required. The paid API is a separate opt-in mode.

## Set up automatic review once

Install the current [Codex CLI](https://developers.openai.com/codex/cli) on PATH and enable Video Understanding in your ChatGPT workspace. You need access to GPT-6.3 Astra and the plugin in the CLI. In the same terminal you use to launch the app, check:

    codex --version
    codex login status
    codex plugin list

If needed, run `codex login` and [choose ChatGPT](https://developers.openai.com/codex/auth). Look for “Logged in using ChatGPT” and an enabled video-tool plugin. Automatic mode refuses API-key sign-ins. If your CLI lacks the plugin, try the manual desktop workflow below.

## Run locally

Install Python 3.10+ and [FFmpeg](https://ffmpeg.org/download.html) with ffprobe and libx264 on your PATH. Clone the repository and enter it.

    git clone https://github.com/Zure1/backseat-goblin.git
    cd backseat-goblin
    python -m venv .venv

On Windows in PowerShell:

    .\.venv\Scripts\python.exe -m pip install -r requirements.txt
    .\.venv\Scripts\python.exe coach.py

On macOS or Linux use Bash, substituting python3 above if necessary.

    .venv/bin/python -m pip install -r requirements.txt
    .venv/bin/python coach.py

Open [127.0.0.1:8765](http://127.0.0.1:8765). Keep the terminal open. Stop with Ctrl+C and close the shell to clear the session key.

1. Drop a trusted MP4, MOV, WebM or MKV onto the page, or browse to a recording in the optional input/ folder. Nothing is scanned automatically. Use H.264 MP4 for reliable browser playback.
2. Select THE FINALS, Other FPS or Any game. Include the game name, mode, role and rank. Try asking “Which fights pulled me away from the cashout, and when should I have rotated?”
3. Choose whether to include audio. All audio tracks are mixed together when enabled, including separate microphone and team chat tracks. Disable audio for silent recordings.
4. Leave **Codex · Automatic** selected and click **Analyze**. Keep the tab open. Click a timestamp to replay it, then download Markdown or HTML before refreshing. Exports contain text only. If your browser cannot decode the video, use the timestamps in an external player.

## What automatic mode does

FFmpeg prepares a temporary clip for each three-minute window with up to ten seconds of overlap. Backseat Goblin runs [codex exec](https://developers.openai.com/codex/noninteractive) in read-only, ephemeral mode with the shell tool disabled, ChatGPT authentication enforced and user configuration skipped. It checks video tool events for returned frames and requested audio, validates the report and converts clip times to original timestamps. A failure stops the review without switching to the API. Save partial results before starting over.

The video plugin can upload clips, including enabled voice chat, to OpenAI. Only share content you have permission to upload. Ephemeral CLI sessions do not guarantee cloud deletion. A 60-minute recording runs 20 Codex sessions. [Plan limits and credits](https://developers.openai.com/codex/pricing) apply, including possible automatic use of existing credits. The app cannot enforce a spending limit. Closing the tab may leave a running clip active.

Start with a short clip. A two-second synthetic recording passed a live Windows CLI test with frames and audio. Full-length gameplay quality, other CLI versions and paid API compatibility still need validation.

## Optional manual Codex workflow

1. Open this repository in the Codex desktop app. [Sign in with ChatGPT](https://developers.openai.com/codex/auth), choose GPT-6.3 Astra and enable Video Understanding. This workflow requires access to the model and a video tool capable of returning audio and frames. Availability depends on your client and workspace.
2. Select **Codex · Manual** and click **Prepare for Codex**. The app creates clips and REVIEW.md in a new ignored input/codex-* folder. Allow space for a temporary source copy and up to roughly 6 GB of clips for 90 minutes.
3. Copy the generated prompt into Codex and send it. This step may upload clips and voices to OpenAI. Only share content you have permission to upload. [Plan limits and credits](https://developers.openai.com/codex/pricing) apply. Existing credits may be used automatically after included usage runs out. The app cannot check your balance or enforce a cap.
4. Import report.json from the generated folder with the same recording selected. You can import partial reports and send the same prompt again to resume. Codex reports are model-generated. The app validates structure and timestamps but cannot independently verify Codex tool usage.
5. Delete the generated folder when finished, including after interrupted preparation. Git ignores it. Local deletion does not remove any Codex conversation or cloud copies.

## Optional paid API mode

Before launching coach.py, set OPENAI_API_KEY in that shell using an [OpenAI key](https://platform.openai.com/api-keys) with Astra access. In PowerShell use the following command.

    $env:OPENAI_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'OpenAI API key' -AsSecureString)).Password

In Bash use the following commands.

    read -rsp 'OpenAI API key ' OPENAI_API_KEY
    export OPENAI_API_KEY

Choose **OpenAI API** in the browser and click **Start paid review**. Keep the tab open. The following billing, transfer and cleanup details apply to API mode.

The server listens on loopback only. Keep it private. The browser copies the source into local temporary storage on review. Allow space for the recording plus roughly 300 MB. FFmpeg creates one MP4 at a time, up to 1600 × 900 and 30 fps. The app sends each clip, your context, the selected profile and the prior practice focus to OpenAI. Only upload footage and voices you have permission to share.

A 15-minute recording uses five analysis requests. A 90-minute recording uses 30. Each covers three minutes plus up to ten seconds of prior context. [Costs](https://developers.openai.com/api/docs/guides/tools-video-understanding#estimate-cost) depend on frames and audio read, reasoning and generated text. There is no built-in spending cap. Closing the tab may leave an in-flight request running.

The app requests store=false and asks OpenAI to delete each uploaded file after use. A crash or interrupted connection can leave files behind. Check your OpenAI Files after interruption or a deletion warning. See [OpenAI data controls](https://developers.openai.com/api/docs/guides/your-data). Temporary local copies are normally removed after processing. Keep keys out of files. Recordings and exports are ignored by Git by default.

## How to interpret a review

[Video understanding](https://developers.openai.com/api/docs/guides/tools-video-understanding) lets Astra choose which parts to inspect. The API prompt asks for a full pass at two frames per second and closer inspection around critical moments. In API mode the app checks for returned frames and, when enabled, audio in every clip. This verifies some evidence from each requested channel. Neither mode guarantees complete coverage, accurate sound attribution, or exact timing. Verify advice against the replay, particularly fast fights, ambiguous HUD cues and patch-specific mechanics.

Each window can return up to four decisions and a practice focus. If a clip fails, export the earlier results before retrying. Restarting repeats paid calls. There is no automatic resume.

## Development

Edit the plain-text coaching instructions in profiles/ to tune the analysis. Run the tests with the virtual environment Python:

    python -m unittest -v

Tests require FFmpeg. They use no API credits. Contributions should use synthetic fixtures and exclude real recordings, personal data and keys.

[MIT license](LICENSE)
