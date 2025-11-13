# 🤖 AI Analyst ERP

Ein AI-gestütztes Datenanalyse-System für ERP-Daten. Stellen Sie Fragen in natürlicher Sprache und erhalten Sie automatisch generierte SQL-Abfragen mit interaktiven Visualisierungen.

## ✨ Features

- **Natürliche Sprache**: Fragen Sie auf Deutsch oder Englisch
- **AI-SQL-Generierung**: OpenAI GPT-4 übersetzt Fragen in SQL
- **Interaktive Charts**: Automatische Visualisierungen
- **Docker-Deployment**: Einfach und schnell

## 🚀 Schnellstart

### Voraussetzungen
- Docker und Docker Compose
- OpenAI API Key

### Installation

1. **Repository klonen**
   ```bash
   git clone <repository-url>
   cd ai_analyst
   ```

2. **Starten**
   ```bash
   ./start.sh
   ```

3. **OpenAI API Key setzen**
   - Bearbeiten Sie die `.env` Datei
   - Fügen Sie Ihren OpenAI API Key hinzu

4. **Nochmal starten**
   ```bash
   ./start.sh
   ```

5. **Browser öffnen**
   - Navigieren Sie zu `http://localhost:8501`

## 💬 Beispiel-Fragen

- "Zeig mir den Umsatz pro Monat im letzten Jahr"
- "Welche Kunden haben die meisten Bestellungen aufgegeben?"
- "Wie entwickeln sich die Bestellungen nach Produktkategorie?"
- "Was ist der durchschnittliche Bestellwert?"

## 🐳 Docker Commands

```bash
./start.sh              # Alles starten
docker-compose down      # Stoppen
docker-compose logs -f   # Logs anzeigen
docker-compose restart   # Neustarten
```

## 📊 Datenbank

Das System verwendet eine PostgreSQL-Datenbank mit:
- **Kunden**: 100 Test-Kunden
- **Produkte**: 200 Produkte in 8 Kategorien
- **Bestellungen**: 500 Bestellungen mit realistischen Daten

## 🔧 Konfiguration

### .env Datei
```env
OPENAI_API_KEY=your_openai_api_key_here
```

### Ports
- **AI Analyst**: http://localhost:8501
- **PostgreSQL**: localhost:5432

## 🛠️ Entwicklung

### Code bearbeiten
```bash
# Services im Hintergrund laufen lassen
docker-compose up -d

# Logs verfolgen
docker-compose logs -f ai_analyst

# Services stoppen
docker-compose down
```

### Database zugreifen
```bash
docker-compose exec postgres psql -U postgres -d erp_test
```

## 📁 Projektstruktur

```
ai_analyst/
├── app.py              # Streamlit Anwendung
├── ai_agent.py         # AI Query Processing
├── database.py         # Database Models
├── db_init.py          # Database Setup
├── start.sh            # Start Script
├── docker-compose.yml  # Docker Konfiguration
├── Dockerfile          # Docker Image
└── requirements.txt    # Python Dependencies
```

## 🚨 Troubleshooting

### Services starten nicht
```bash
docker-compose logs
docker-compose down
docker-compose up --build
```

### Database Probleme
```bash
docker-compose exec ai_analyst python db_init.py
```

### Alles zurücksetzen
```bash
docker-compose down -v
docker system prune -f
./start.sh
```

---

**Einfach. Schnell. Effektiv. 🤖**