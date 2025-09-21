# Truth Guardian Deployment Guide

## 🚀 Quick Start

### Prerequisites
- Python 3.13+ with pip
- Chrome/Edge browser for extension
- Google API key for Gemini AI

### Backend Setup
```bash
cd backend/
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Environment Configuration
Create `.env` file in `backend/` directory:
```env
GOOGLE_API_KEY=your_gemini_api_key_here
GOOGLE_CLOUD_PROJECT=your_project_id  # Optional for Vertex AI
```

### Start the Server
```bash
cd backend/
source venv/bin/activate
python main.py
```
Server will start on `http://localhost:8000`

### Chrome Extension Setup
1. Open Chrome and navigate to `chrome://extensions/`
2. Enable "Developer mode" (top right toggle)
3. Click "Load unpacked" 
4. Select the `frontend/` directory
5. The Truth Guardian extension should now appear in your extensions

## 🧪 Testing

### Backend Tests
```bash
cd backend/
source venv/bin/activate
python -m pytest src/modules/ -v
```

### Integration Test
```bash
# Start server first
python main.py

# In another terminal:
curl -X POST "http://localhost:8000/misinfo-check" \
  -H "Content-Type: application/json" \
  -d '{"content": "Test content", "source": "browser"}'
```

### Extension Test
1. Navigate to any webpage with text content
2. Click the Truth Guardian extension icon
3. Click "Validate Content" 
4. Check the side panel for results and educational tips

## 📊 API Endpoints

### Health Check
```http
GET /health
Response: {"status": "healthy"}
```

### Misinformation Check
```http
POST /misinfo-check
Content-Type: application/json

{
  "content": "Text content to analyze",
  "source": "browser" | "mobile" | "whatsapp"
}

Response:
{
  "highlights": [...],
  "sources": [...], 
  "confidence": 0.0-1.0,
  "summary": "...",
  "tutorials": [...]
}
```

## ⚠️ API Rate Limits

The system uses Google's Gemini AI which has rate limits:
- **Free tier**: 15 requests per minute
- **Paid tier**: Higher limits available

### Rate Limit Handling
- The system includes automatic fallbacks
- Errors are gracefully handled
- Consider implementing request queuing for high usage

## 🔧 Configuration

### Backend Configuration
- **Port**: Default 8000 (configurable in `main.py`)
- **CORS**: Currently allows all origins (adjust for production)
- **Timeout**: 60s for AI processing

### Extension Configuration  
- **Manifest**: Version 3 compatible
- **Permissions**: Active tab, storage, side panel
- **Background**: Service worker based

## 📈 Monitoring

### Health Monitoring
Monitor the `/health` endpoint for service availability.

### Performance Metrics
- Response times: 5-30 seconds typical
- Memory usage: Moderate (AI model loading)
- API calls: 1-3 per request (Gemini + medical tools)

## 🔒 Security

### API Security
- Input validation on all endpoints
- Request size limits
- Error message sanitization
- CORS configuration

### Extension Security
- Content Security Policy enforced
- Minimal permissions requested
- Secure message passing

## 🛠️ Troubleshooting

### Common Issues

#### Server Won't Start
```bash
# Check if port is in use
lsof -i :8000

# Kill existing process
pkill -f "python main.py"
```

#### API Key Issues
- Verify `GOOGLE_API_KEY` is set correctly
- Check API key permissions in Google Cloud Console
- Monitor API quota usage

#### Extension Not Loading
- Check Chrome extensions page for errors
- Verify manifest.json syntax
- Check browser console for JavaScript errors

#### Slow Response Times
- Monitor API rate limits
- Check network connectivity
- Consider caching strategies

### Log Files
- Backend logs: Console output (configure logging as needed)
- Extension logs: Browser developer tools console

## 🚀 Production Deployment

### Backend Production
1. Use production WSGI server (gunicorn, uvicorn)
2. Configure proper logging
3. Set up monitoring (health checks, metrics)
4. Configure load balancing if needed
5. Set production CORS origins

### Extension Distribution
1. Package extension for Chrome Web Store
2. Update manifest for production URLs
3. Test across different browser versions
4. Submit for review

### Scaling Considerations
- API rate limiting and queuing
- Database for caching results
- CDN for static assets
- Monitoring and alerting

## 📞 Support

### Documentation
- API documentation: Available in code comments
- Extension guide: See README.md
- Architecture: See IMPLEMENTATION_REPORT.md

### Development
- All tests should pass before deployment
- Follow existing code patterns
- Update documentation for changes

---

**Version**: Truth Guardian v1.0  
**Last Updated**: September 19, 2025
**Status**: Production Ready ✅
