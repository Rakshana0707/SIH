# 🛡️ Smart Tourist Safety Monitoring & Incident Response System

A comprehensive AI-powered system leveraging Blockchain, Geo-Fencing, and IoT technologies to ensure tourist safety in high-risk areas like Northeast India.

## 🌟 Key Features

### 🔐 Digital Tourist ID Generation Platform
- **Blockchain-based secure ID system**
- KYC integration (Aadhaar/Passport)
- Trip itinerary and emergency contacts
- Time-bound validity for visit duration

### 📱 Mobile Application for Tourists
- **Auto-assigned Tourist Safety Score** based on travel patterns
- **Geo-fencing alerts** for high-risk/restricted zones
- **Panic Button** with live location sharing
- **Real-time tracking** (opt-in) for families and law enforcement
- **Multilingual support** (10+ Indian languages + English)

### 🤖 AI-Based Anomaly Detection
- Sudden location drop-offs detection
- Prolonged inactivity monitoring
- Route deviation from planned itinerary
- Missing/silent/distress behavior flagging

### 📊 Tourism Department & Police Dashboard
- **Real-time visualizations** of tourist clusters
- **Heat maps** of high-risk zones
- Digital ID records and alert history access
- **Automated E-FIR generation** for missing persons

### 🔒 Data Privacy & Security
- End-to-end encryption
- Compliance with data protection laws
- Tamper-proof blockchain records

## 🏗️ System Architecture

```
smart-tourist-safety/
├── backend/                    # Flask API server
│   ├── app.py                 # Main application
│   ├── ai_anomaly_detection.py # AI behavior analysis
│   └── templates/
│       └── index.html         # Tourist registration interface
├── blockchain/                 # Blockchain implementation
│   └── blockchain.py          # Digital ID generation
├── dashboard/                  # Authority dashboard
│   └── dashboard.html         # Real-time monitoring
├── mobile-app/                # Mobile interface
│   └── mobile-app.html        # Tourist mobile app
└── requirements.txt           # Dependencies
```

## 🚀 Quick Start

### 1. Installation
```bash
cd smart-tourist-safety
pip install -r requirements.txt
```

### 2. Initialize Database & Blockchain
```bash
cd backend
python app.py
```

### 3. Access System Components

**Tourist Registration & Services:**
- Open: `http://localhost:5000`
- Register for digital ID
- Track location and receive alerts
- Use emergency panic button

**Mobile App Interface:**
- Open: `mobile-app/mobile-app.html`
- Mobile-optimized tourist interface
- Panic button and emergency contacts
- Multilingual support

**Authority Dashboard:**
- Open: `dashboard/dashboard.html`
- Real-time tourist monitoring
- Incident management
- Risk zone analysis

**Blockchain System:**
```bash
cd blockchain
python blockchain.py
```

## 🔧 API Endpoints

### Tourist Services
- `POST /api/register` - Register new tourist
- `POST /api/location` - Update location with geo-fence check
- `POST /api/panic` - Emergency panic button

### Dashboard Services
- `GET /api/dashboard/tourists` - Get all active tourists
- `GET /api/dashboard/incidents` - Get active incidents
- `GET /api/init-zones` - Initialize risk zones

## 🧠 AI Anomaly Detection Features

### Location-Based Anomalies
- **Location Dropout**: No signal for 2+ hours
- **Prolonged Inactivity**: <50m movement in 4+ hours
- **Route Deviation**: >10km from planned itinerary
- **High-Risk Zone Entry**: Automatic alerts

### Behavioral Pattern Analysis
- **Panic Patterns**: Multiple distress indicators
- **Speed Anomalies**: Unusual movement patterns
- **Time-Based Risks**: Night-time activity in risky areas

### Risk Assessment
- **Risk Levels**: LOW → MEDIUM → HIGH → CRITICAL
- **Automated Alerts**: Immediate notification system
- **E-FIR Generation**: Automatic case filing

## 🔐 Blockchain Features

### Digital Identity Management
- Secure tourist ID generation
- Tamper-proof record keeping
- KYC data encryption
- Visit validity tracking

### Transaction Logging
- Location updates
- Security incidents
- Emergency responses
- Audit trail maintenance

## 🌍 Multilingual Support

**Supported Languages:**
- English
- हिंदी (Hindi)
- অসমীয়া (Assamese)
- বাংলা (Bengali)
- తెలుగు (Telugu)
- தமிழ் (Tamil)
- മലയാളം (Malayalam)
- ಕನ್ನಡ (Kannada)
- ગુજરાતી (Gujarati)
- मराठी (Marathi)

## 📊 Dashboard Features

### Real-Time Monitoring
- Active tourist count and locations
- Safety score distribution
- Incident tracking and response
- Risk zone heat maps

### Analytics & Reporting
- Tourist movement patterns
- High-risk area identification
- Response time analysis
- Safety trend reports

## 🚨 Emergency Response System

### Panic Button Features
- 3-second hold activation
- GPS location sharing
- Multi-channel alerts (Police, Family, Medical)
- Automated incident logging

### Response Coordination
- Nearest unit dispatch
- Emergency contact notification
- Real-time status updates
- Evidence preservation

## 🔒 Security & Privacy

### Data Protection
- End-to-end encryption
- GDPR compliance
- Minimal data collection
- User consent management

### Blockchain Security
- Immutable records
- Distributed verification
- Hash-based integrity
- Cryptographic signatures

## 🎯 Use Cases

### For Tourists
- Secure digital identity
- Real-time safety alerts
- Emergency assistance
- Family location sharing

### For Authorities
- Tourist monitoring
- Incident response
- Risk assessment
- Evidence management

### For Tourism Industry
- Safety assurance
- Reputation management
- Visitor analytics
- Emergency preparedness

## 🚀 Future Enhancements

### IoT Integration
- Smart bands/tags for high-risk areas
- Health monitoring sensors
- Environmental hazard detection
- Automated SOS triggers

### Advanced AI Features
- Predictive risk modeling
- Behavioral pattern learning
- Weather-based alerts
- Crowd density analysis

### Integration Capabilities
- Government databases
- Hotel management systems
- Transportation networks
- Medical emergency services

## 📞 Emergency Contacts

- **Police**: 100
- **Medical Emergency**: 108
- **Tourist Helpline**: 1363
- **Fire Service**: 101

## 🤝 Contributing

This system is designed for implementation by tourism departments and law enforcement agencies. For customization and deployment assistance, please contact the development team.

## 📄 License

This project is developed for public safety and tourism security purposes. Please ensure compliance with local data protection and privacy laws before deployment.