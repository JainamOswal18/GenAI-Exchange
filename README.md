# Truth Guardian - Misinformation Detection & Education Platform

A Chrome extension that uses AI to detect misinformation and provide personalized educational content to help users develop critical thinking skills.

## 🚀 Features

### Misinformation Detection
- **Smart Content Analysis**: Uses Gemini AI to analyze webpage content for misinformation
- **Confidence-Based Highlighting**: Visual indicators with color-coded confidence levels
  - 🔴 High confidence misinformation (red)
  - 🟠 Medium confidence questionable content (orange)  
  - 🟡 Low confidence uncertain content (yellow)
  - 🟢 Verified accurate content (green)
- **Source Evidence**: Integration with WHO, PubMed, Wikipedia, and medical databases

### Educational System
- **8 Tutorial Types**: Personalized educational content based on detected misinformation
  - Clickbait Detection
  - Emotional Manipulation Recognition
  - Deepfakes Identification  
  - Source Verification Techniques
  - Fact-Checking Methods
  - Logical Fallacies
  - Confirmation Bias Awareness
  - Misinformation Tactics
- **Progressive Learning**: Beginner, intermediate, and advanced difficulty levels
- **Interactive Content**: Expandable tutorial cards with practical tips and examples

### User Interface
- **Chrome Side Panel**: Three-tab interface with validation results and educational content
- **Modern Design**: Synthwave-inspired theme with light/dark mode toggle
- **Interactive Chat**: AI assistant for questions about analyzed content
- **Responsive Layout**: Optimized for different screen sizes

## 🏗️ Architecture

### Backend (`/backend`)
- **FastAPI**: Modern Python web framework with automatic API documentation
- **Modular Design**: Clean separation with `src/modules/` structure
- **AI Integration**: Vertex AI with Gemini fallback for reliability
- **Medical Tools**: Integration with existing WHO, PubMed, Wikipedia tools
- **Comprehensive Testing**: 32 unit tests with 100% pass rate

### Frontend (`/frontend`)
- **Chrome Extension**: Manifest V3 compatible with side panel API
- **Vanilla JavaScript**: No external dependencies for fast loading
- **Content Script**: Advanced DOM manipulation for highlighting
- **Modern CSS**: CSS Grid/Flexbox with custom properties for theming

## 📋 Prerequisites

- **Python 3.13+** with pip
- **Chrome/Edge Browser** for extension
- **Google API Key** for Gemini AI ([Get it here](https://makersuite.google.com/app/apikey))

## 🚀 Quick Start

### 1. Backend Setup

```bash
cd backend/
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Environment Configuration

Create `.env` file in `backend/` directory:
```env
GOOGLE_API_KEY=your_gemini_api_key_here
GOOGLE_CLOUD_PROJECT=your_project_id  # Optional for Vertex AI
```

### 3. Start the Server

```bash
cd backend/
source venv/bin/activate
python main.py
```
Server starts at `http://localhost:8000`

### 4. Chrome Extension Setup

1. Open Chrome → `chrome://extensions/`
2. Enable "Developer mode" (top right)
3. Click "Load unpacked" → Select `frontend/` directory
4. Truth Guardian extension appears in toolbar

### 5. Usage

1. Navigate to any webpage with content
2. Click Truth Guardian extension icon
3. Click "Validate Content"
4. View results in the side panel:
   - **Content Tab**: Original webpage content
   - **Validation Tab**: Misinformation analysis + Learning Tips
   - **Assistant Tab**: Interactive AI chat

## 🧪 Testing

### Run All Tests
```bash
cd backend/
source venv/bin/activate
python -m pytest src/modules/ -v
```

### Integration Test
```bash
# Start server first
python main.py

# Test endpoint
curl -X POST "http://localhost:8000/misinfo-check" \
  -H "Content-Type: application/json" \
  -d '{"content": "Test content", "source": "browser"}'
```

## 📊 API Reference

### Health Check
```http
GET /health
Response: {"status": "healthy"}
```

### Misinformation Analysis
```http
POST /misinfo-check
Content-Type: application/json

Request:
{
  "content": "Text content to analyze",
  "source": "browser" | "mobile" | "whatsapp"
}

Response:
{
  "highlights": [
    {
      "incorrect_text": "Misinformation claim",
      "correct_text": "Factual correction", 
      "confidence": 0.95,
      "start_pos": 0,
      "end_pos": 20
    }
  ],
  "sources": [
    {
      "title": "WHO Information",
      "url": "https://who.int/...",
      "excerpt": "Authoritative information...",
      "credibility_score": 0.95,
      "source_type": "government"
    }
  ],
  "confidence": 0.87,
  "summary": "Analysis summary...",
  "tutorials": [
    {
      "title": "How to Spot Clickbait",
      "type": "clickbait",
      "level": "beginner",
      "content": "Educational content...",
      "key_points": ["Point 1", "Point 2"],
      "examples": ["Example 1", "Example 2"],
      "warning_signs": ["Sign 1", "Sign 2"],
      "tips": ["Tip 1", "Tip 2"]
    }
  ]
}
```

## ⚠️ Important Notes

### API Rate Limits
- **Gemini API**: 15 requests/minute (free tier)
- **Fallback Systems**: Automatic error handling and retries
- **Production**: Consider API quotas for high usage

### Performance
- **Response Time**: 5-30 seconds typical
- **Memory Usage**: Moderate (AI model loading)
- **Browser Impact**: Minimal resource usage

## 🔧 Development

### Project Structure
```
MediCheck/
├── backend/
│   ├── src/modules/
│   │   ├── misinfo_check/     # Main misinformation detection
│   │   └── edu_tutor/         # Educational tutorial generation
│   ├── main.py                # FastAPI server
│   ├── requirements.txt       # Python dependencies
│   └── test*.py              # Test files
├── frontend/
│   ├── content.js            # Content script for highlighting
│   ├── sidebar.js            # Side panel functionality
│   ├── popup.js              # Extension popup
│   └── manifest.json         # Extension configuration
├── IMPLEMENTATION_REPORT.md   # Detailed technical report
├── DEPLOYMENT_GUIDE.md       # Production deployment guide
└── README.md                 # This file
```

### Running Tests
```bash
# Backend unit tests
cd backend/
python -m pytest src/modules/ -v

# Manual UI testing
# Open frontend/test_highlighting.html in browser
# Open frontend/test_sidebar_tutorials.html for tutorial testing
```

## 🛠️ Troubleshooting

### Common Issues

**Server Won't Start**
```bash
# Check port usage
lsof -i :8000
# Kill existing process  
pkill -f "python main.py"
```

**API Rate Limits**
- Monitor Google Cloud Console for quota usage
- Implement request caching for repeated content
- Consider upgrading to paid tier for production

**Extension Not Loading**
- Check `chrome://extensions/` for error messages
- Verify manifest.json syntax
- Check browser console for JavaScript errors

**Slow Performance**
- Check network connectivity
- Monitor API response times
- Consider local caching strategies

## 📈 Production Deployment

See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for detailed production setup instructions.

### Key Considerations
- Use production WSGI server (gunicorn/uvicorn)
- Configure proper CORS origins
- Set up monitoring and logging
- Implement request queuing for rate limiting
- Package extension for Chrome Web Store

## 🎯 Educational Impact

### Learning Outcomes
- **Critical Thinking**: Users learn to question and verify information
- **Source Evaluation**: Skills to assess credibility and bias
- **Pattern Recognition**: Identify common misinformation tactics
- **Digital Literacy**: Understanding of online information ecosystems

### Tutorial Effectiveness
- **Personalized**: Content tailored to specific misinformation encountered
- **Practical**: Real-world examples and actionable tips
- **Progressive**: Difficulty scaling from beginner to advanced
- **Interactive**: Engaging format with expandable content

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

### Development Guidelines
- Follow existing code patterns
- Add tests for new features
- Update documentation
- Ensure all tests pass

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Google Gemini AI** for language model capabilities
- **WHO, PubMed, Wikipedia** for authoritative medical information
- **Chrome Extensions Team** for the Side Panel API
- **FastAPI Community** for excellent documentation and support

---

**Version**: Truth Guardian v1.0  
**Status**: Production Ready ✅  
**Last Updated**: 2025-09-19

**🚀 Ready to fight misinformation with education!**