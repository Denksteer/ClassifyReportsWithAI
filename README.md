# Report Classifier

Classify `.txt` and `.md` reports in a folder as `bug`, `question`, or
`feature_request` with a local Ollama model. The script writes
`classification_summary.csv` into the same folder as the reports.

## Setup

1. Install Python 3.10 or later.
2. Install [Ollama](https://ollama.com/) and start it.
3. Pull the default model:

   ```powershell
   ollama pull gemma4
   ```

   If your Ollama installation uses a different Gemma 4 model tag, set it with
   `OLLAMA_MODEL` or pass `--model`.
4. From the project folder, install the Python dependency:

   ```powershell
   python -m pip install -r requirements.txt
   ```

Ollama's Python client connects to the local Ollama service. To use a non-default
Ollama server, configure the client's `OLLAMA_HOST` environment variable as
described in the [Ollama Python library documentation](https://github.com/ollama/ollama-python).

## Run and verify

The workspace includes five example reports in `reports/`. From the project
folder, run:

```powershell
python classify_reports.py
```

The default input folder is `./reports`. The script reads each `.txt` or `.md`
file and generates `reports/classification_summary.csv` with the columns
`filename`, `category`, and `summary`. To classify another folder:

```powershell
python classify_reports.py "C:\path\to\reports"
```

To select a model other than the default `gemma4`:

```powershell
python classify_reports.py --model gemma4:latest
```

The model must return one of the three allowed categories and a non-empty
one-sentence reason. If Ollama is unavailable or the model response is invalid,
the script reports the error rather than writing a misleading summary.
