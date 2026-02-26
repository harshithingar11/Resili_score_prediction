# Ollama Setup Guide for ResiliScore AI Reports

This guide will help you set up Llama AI (via Ollama) for generating intelligent credit risk reports.

## What is Ollama?

Ollama is a free, local AI runtime that lets you run large language models like Llama on your own computer. No API keys or cloud costs required!

## Installation Steps

### 1. Download and Install Ollama

**Windows:**
1. Visit https://ollama.ai/download
2. Download the Windows installer
3. Run the installer and follow the prompts
4. Ollama will start automatically after installation

**Verify Installation:**
Open PowerShell and run:
```powershell
ollama --version
```

### 2. Pull the Llama Model

Download the Llama 3.2 model (recommended for this project):

```powershell
ollama pull llama3.2
```

**Alternative Models** (if you want to try different ones):
- `ollama pull llama3.2:1b` - Smaller, faster (1B parameters)
- `ollama pull llama3.1` - Larger, more capable (8B parameters)
- `ollama pull llama2` - Previous version

### 3. Verify Ollama is Running

Check if Ollama service is running:
```powershell
ollama list
```

You should see the models you've pulled.

### 4. Test the Model

Try a quick test:
```powershell
ollama run llama3.2 "What is credit risk?"
```

Press `Ctrl+D` or type `/bye` to exit the chat.

### 5. Configure ResiliScore

The backend is already configured to use Ollama. Check [backend/.env](../backend/.env):

```
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
```

### 6. Start Your Backend Server

```powershell
cd backend
python app.py
```

You should see in the logs:
```
INFO: Ollama is running. Available models: ['llama3.2']
INFO: Using Llama model: llama3.2
```

## Usage

Once Ollama is running:

1. Navigate to **New Prediction** tab
2. Fill in the credit risk form
3. Click **Get Prediction**
4. The AI-generated report will automatically appear below the results
5. Click **Regenerate Report** if you want a fresh analysis

## Troubleshooting

### Issue: "Ollama not available"

**Solution:**
1. Make sure Ollama is installed and running
2. Check if the service is running: `Get-Service Ollama` (Windows)
3. Restart Ollama: Close and reopen the Ollama app

### Issue: "No models found in Ollama"

**Solution:**
Pull a model first:
```powershell
ollama pull llama3.2
```

### Issue: Report generation is slow

**Solution:**
1. Use a smaller model: `ollama pull llama3.2:1b`
2. Update `.env` to use the smaller model:
   ```
   OLLAMA_MODEL=llama3.2:1b
   ```
3. Restart the backend server

### Issue: Model not responding

**Solution:**
1. Check Ollama logs: `ollama serve` (in a separate terminal)
2. Restart Ollama service
3. Pull the model again: `ollama pull llama3.2`

## Model Comparison

| Model | Size | Speed | Quality | Recommended For |
|-------|------|-------|---------|-----------------|
| llama3.2:1b | ~1GB | Fast | Good | Quick responses, limited resources |
| llama3.2 | ~2GB | Medium | Better | Balanced performance (recommended) |
| llama3.1 | ~4GB | Slower | Best | Detailed analysis, powerful hardware |

## Performance Tips

1. **First Generation is Slower**: The first report takes longer as the model loads into memory
2. **Keep Ollama Running**: Don't close the Ollama app while using the backend
3. **System Requirements**: 
   - Minimum: 8GB RAM
   - Recommended: 16GB RAM for larger models

## Fallback Mode

If Ollama is not available, the system automatically uses a template-based fallback report generator. While not AI-powered, it still provides useful credit risk analysis.

## Benefits of Using Llama via Ollama

✅ **Free** - No API costs
✅ **Private** - Data stays on your machine
✅ **Fast** - No network latency
✅ **Offline** - Works without internet
✅ **Customizable** - Choose different models

## Need Help?

- Ollama Documentation: https://ollama.ai/docs
- Ollama GitHub: https://github.com/ollama/ollama
- Model Library: https://ollama.ai/library
