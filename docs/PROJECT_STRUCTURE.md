# Project Structure

## Directory Layout

```
inbox-whisperer/
├── .kiro/                      # Kiro spec files
│   └── specs/
│       └── inbox-whisperer/
│           ├── design.md       # Design document
│           ├── requirements.md # Requirements document
│           └── tasks.md        # Implementation tasks
│
├── src/
│   ├── backend/                # Python backend application
│   │   └── __init__.py
│   │
│   └── frontend/               # React frontend application
│       ├── public/             # Static assets
│       ├── src/                # React source code
│       ├── node_modules/       # Node dependencies
│       ├── package.json        # Frontend dependencies
│       ├── tailwind.config.js  # Tailwind CSS configuration
│       ├── postcss.config.js   # PostCSS configuration
│       ├── vite.config.ts      # Vite build configuration
│       └── tsconfig.json       # TypeScript configuration
│
├── config/                     # Configuration files
│   └── config.example.yaml     # Example configuration
│
├── digest/                     # Generated digest files
│   └── .gitkeep
│
├── tests/                      # Test files
│   └── __init__.py
│
├── venv/                       # Python virtual environment
│
├── .gitignore                  # Git ignore rules
├── README.md                   # Project documentation
├── requirements.txt            # Python dependencies
└── PROJECT_STRUCTURE.md        # This file
```

## Backend Structure (to be implemented)

```
src/backend/
├── __init__.py
├── main.py                     # CLI entry point
├── models.py                   # Pydantic data models
├── config.py                   # Configuration management
├── email_fetcher.py            # IMAP email fetching
├── llm_classifier.py           # LLM-based classification
├── summarizer.py               # LLM-based summarization
├── digest_generator.py         # Digest file generation
├── notification_service.py     # Telegram notifications
└── archive_service.py          # Email archiving
```

## Frontend Structure (to be implemented)

```
src/frontend/src/
├── components/                 # React components
│   ├── App.tsx                 # Root component
│   ├── DigestViewer.tsx        # Main digest view
│   ├── CategoryCard.tsx        # Category display
│   ├── EmailItem.tsx           # Individual email
│   ├── StatsSection.tsx        # Statistics display
│   ├── ThemeToggle.tsx         # Theme switcher
│   └── DigestSelector.tsx      # Past digest selector
│
├── hooks/                      # Custom React hooks
│   ├── useTheme.ts             # Theme management
│   └── useBackendExecution.ts  # Backend script execution
│
├── types/                      # TypeScript type definitions
│   └── index.ts                # Shared types
│
├── utils/                      # Utility functions
│   └── digestLoader.ts         # Digest file loading
│
├── styles/                     # Additional styles
│   └── index.css               # Global styles
│
├── main.tsx                    # React entry point
└── index.css                   # Tailwind imports
```

## Configuration Files

- `config/config.yaml` - Main configuration (not tracked in git)
- `config/config.example.yaml` - Example configuration template

## Generated Files

- `digest/digest_TIMESTAMP.json` - JSON digest files
- `digest/digest_TIMESTAMP.md` - Markdown digest files

## Dependencies

### Backend (Python)
- pydantic - Data validation
- python-dotenv - Environment variables
- openai - LLM API client
- python-telegram-bot - Telegram notifications
- hypothesis - Property-based testing
- PyYAML - YAML configuration parsing

### Frontend (Node.js)
- react - UI framework
- vite - Build tool
- tailwindcss - CSS framework
- react-icons - Icon library
- date-fns - Date formatting
- fast-check - Property-based testing
