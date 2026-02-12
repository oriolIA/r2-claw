# 🦑 r2-claw

**R2-CLAW: Your OpenClaw Dashboard**

Inspired by R2-D2 — resourceful, calm under pressure, loyal, and heroic.

> "Beep boop" — *Translation: "I'll figure it out"*

---

**Dashboard web per controlar i gestionar els teus projectes OpenClaw.**

Accessible des de qualsevol lloc (local i remot) a través del Gateway OpenClaw.

## Característiques

- 📊 **Visió general** de tots els projectes actius
- 🚀 **Gestió de tasques** cron
- 💬 **Monitorització de sessions**
- 📁 **Gestió de memòria** i fitxers
- ⚙️ **Configuració** del sistema
- 🔐 **Autenticació** segura

## Ús

```bash
# Instal·lar dependències
pip install -r requirements.txt

# Executar el servidor
python -m uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

Obrir: http://localhost:8000

## Accés remot

Accedeix des de qualsevol lloc a través del Gateway OpenClaw:
```
https://gateway.openclaw.ai/your-instance/claw-dashboard
```

## Estructura

```
claw-dashboard/
├── src/
│   ├── api/          # Endpoints FastAPI
│   ├── core/         # Lògica de negoci
│   └── services/     # Serveis externs (OpenClaw, GitHub...)
├── frontend/          # Interfície web
├── tests/            # Tests unitaris
└── requirements.txt  # Dependències
```

## API Endpoints

| Mètode | Endpoint | Descripció |
|--------|----------|------------|
| GET | `/api/projects` | Llistar projectes |
| GET | `/api/cron` | Tasques cron actives |
| GET | `/api/sessions` | Sessions actives |
| GET | `/api/memory` | Memòria recent |

---

**Autor:** clawbot 🦑
