# Design Document

## Overview

Inbox Whisperer is a two-tier system consisting of a Python backend script and a React frontend dashboard. The backend handles email fetching via IMAP, LLM-based classification and summarization, and digest generation. The frontend provides a polished, modern interface for viewing digests with category-based organization, statistics, and theme support.

The system follows a file-based data exchange pattern where the backend generates JSON and Markdown digest files that the frontend consumes. This decoupled architecture allows the backend to run independently (via CLI or cron) while the frontend provides on-demand visualization.

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        User                                  │
└────────────┬────────────────────────────────┬───────────────┘
             │                                 │
             │ CLI                             │ Browser
             │                                 │
┌────────────▼─────────────┐      ┌───────────▼──────────────┐
│   Python Backend Script  │      │   React UI Dashboard     │
│                          │      │                          │
│  ┌────────────────────┐  │      │  ┌────────────────────┐  │
│  │  Email Fetcher     │  │      │  │  Digest Viewer     │  │
│  └────────────────────┘  │      │  └────────────────────┘  │
│  ┌────────────────────┐  │      │  ┌────────────────────┐  │
│  │  LLM Classifier    │  │      │  │  Category Cards    │  │
│  └────────────────────┘  │      │  └────────────────────┘  │
│  ┌────────────────────┐  │      │  ┌────────────────────┐  │
│  │  Summarizer        │  │      │  │  Stats Section     │  │
│  └────────────────────┘  │      │  └────────────────────┘  │
│  ┌────────────────────┐  │      │  ┌────────────────────┐  │
│  │  Digest Generator  │  │      │  │  Theme Manager     │  │
│  └────────────────────┘  │      │  └────────────────────┘  │
└────────────┬─────────────┘      └───────────▲──────────────┘
             │                                 │
             │ Writes                          │ Reads
             │                                 │
        ┌────▼─────────────────────────────────┴────┐
        │         Digest Files (JSON/MD)            │
        │         digest/digest_TIMESTAMP.json      │
        │         digest/digest_TIMESTAMP.md        │
        └───────────────────────────────────────────┘
```

### Technology Stack

**Backend:**
- Python 3.9+
- `imaplib` for IMAP email fetching
- `email` library for parsing email content
- OpenAI API or similar LLM service for classification/summarization
- `python-telegram-bot` for optional notifications
- `pydantic` for data validation
- `python-dotenv` for configuration management

**Frontend:**
- React 18+
- Tailwind CSS for styling
- Vite for build tooling
- React Icons for category icons
- date-fns for timestamp formatting
- Local storage for theme persistence

## Components and Interfaces

### Backend Components

#### 1. Email Fetcher (`email_fetcher.py`)

**Responsibility:** Connect to IMAP server and retrieve unread emails

**Interface:**
```python
class EmailFetcher:
    def __init__(self, config: IMAPConfig):
        """Initialize with IMAP configuration"""
        
    def connect(self) -> bool:
        """Establish IMAP connection"""
        
    def fetch_unread_emails(self) -> List[RawEmail]:
        """Fetch all unread emails from inbox"""
        
    def disconnect(self) -> None:
        """Close IMAP connection"""
```

**Key Methods:**
- `connect()`: Establishes SSL connection to IMAP server
- `fetch_unread_emails()`: Searches for UNSEEN emails and retrieves full content
- `_parse_email()`: Extracts sender, subject, date, body from raw email

#### 2. LLM Classifier (`llm_classifier.py`)

**Responsibility:** Classify emails into predefined categories using LLM

**Interface:**
```python
class LLMClassifier:
    def __init__(self, api_key: str, model: str = "gpt-4"):
        """Initialize with LLM API credentials"""
        
    def classify_email(self, email: RawEmail) -> str:
        """Classify single email into category"""
        
    def classify_batch(self, emails: List[RawEmail]) -> List[str]:
        """Classify multiple emails in parallel"""
```

**Prompt Design:**
```
You are an email classification assistant. Classify the following email into exactly ONE category.

Categories: Work, Personal, Newsletters, Promotions, Urgent, Low Priority

Email:
From: {sender}
Subject: {subject}
Body: {body_preview}

Respond with only the category name, nothing else.
```

#### 3. Summarizer (`summarizer.py`)

**Responsibility:** Generate concise summaries of email content

**Interface:**
```python
class Summarizer:
    def __init__(self, api_key: str, model: str = "gpt-4"):
        """Initialize with LLM API credentials"""
        
    def summarize_email(self, email: RawEmail) -> str:
        """Generate summary for single email"""
        
    def summarize_batch(self, emails: List[RawEmail]) -> List[str]:
        """Generate summaries for multiple emails in parallel"""
```

**Prompt Design:**
```
Summarize the following email in 2-3 sentences (max 100 words). Focus on key information, action items, and deadlines.

Email:
From: {sender}
Subject: {subject}
Body: {body}

Summary:
```

#### 4. Digest Generator (`digest_generator.py`)

**Responsibility:** Aggregate processed emails into structured digest files

**Interface:**
```python
class DigestGenerator:
    def __init__(self, output_dir: str):
        """Initialize with output directory path"""
        
    def generate_digest(self, emails: List[ProcessedEmail]) -> Digest:
        """Create digest from processed emails"""
        
    def save_json(self, digest: Digest, filepath: str) -> None:
        """Save digest as JSON file"""
        
    def save_markdown(self, digest: Digest, filepath: str) -> None:
        """Save digest as Markdown file"""
```

#### 5. Notification Service (`notification_service.py`)

**Responsibility:** Send optional Telegram notifications

**Interface:**
```python
class NotificationService:
    def __init__(self, bot_token: str, chat_id: str):
        """Initialize with Telegram credentials"""
        
    def send_digest_notification(self, digest: Digest) -> bool:
        """Send notification with digest summary"""
```

#### 6. Archive Service (`archive_service.py`)

**Responsibility:** Move low-priority emails to archive folder

**Interface:**
```python
class ArchiveService:
    def __init__(self, imap_connection):
        """Initialize with active IMAP connection"""
        
    def archive_emails(self, email_ids: List[str]) -> int:
        """Archive specified emails, return count of successful archives"""
```

### Frontend Components

#### 1. App Component (`App.tsx`)

**Responsibility:** Root component managing global state and routing

**Props:** None

**State:**
- `currentDigest`: Currently displayed digest
- `availableDigests`: List of all digest files
- `theme`: Current theme (dark/light)
- `isGenerating`: Backend script execution status

#### 2. DigestViewer Component (`DigestViewer.tsx`)

**Responsibility:** Main view displaying the email digest

**Props:**
```typescript
interface DigestViewerProps {
  digest: Digest;
  onGenerateNew: () => void;
  isGenerating: boolean;
}
```

**Renders:**
- Header with digest timestamp
- Generate Digest button
- Stats Section
- Category Cards grid

#### 3. CategoryCard Component (`CategoryCard.tsx`)

**Responsibility:** Display emails grouped by category

**Props:**
```typescript
interface CategoryCardProps {
  category: string;
  emails: ProcessedEmail[];
  icon: IconType;
  isExpanded: boolean;
  onToggle: () => void;
}
```

**Features:**
- Collapsible email list
- Category icon and name
- Email count badge
- Individual email items with sender, subject, summary

#### 4. StatsSection Component (`StatsSection.tsx`)

**Responsibility:** Display email statistics and distribution

**Props:**
```typescript
interface StatsSectionProps {
  digest: Digest;
}
```

**Displays:**
- Total email count
- Urgent email count (highlighted)
- Category distribution chart
- Percentage breakdown

#### 5. EmailItem Component (`EmailItem.tsx`)

**Responsibility:** Display individual email summary

**Props:**
```typescript
interface EmailItemProps {
  email: ProcessedEmail;
}
```

**Displays:**
- Sender name and email
- Subject line
- Summary text
- Timestamp (relative format)

#### 6. ThemeToggle Component (`ThemeToggle.tsx`)

**Responsibility:** Toggle between dark and light themes

**Props:**
```typescript
interface ThemeToggleProps {
  theme: 'dark' | 'light';
  onToggle: () => void;
}
```

#### 7. DigestSelector Component (`DigestSelector.tsx`)

**Responsibility:** Allow selection of past digests

**Props:**
```typescript
interface DigestSelectorProps {
  digests: DigestMetadata[];
  currentDigest: string;
  onSelect: (digestId: string) => void;
}
```

## Data Models

### Backend Data Models

```python
from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import List, Optional

class RawEmail(BaseModel):
    """Email as fetched from IMAP server"""
    id: str
    sender: EmailStr
    sender_name: str
    subject: str
    body: str
    date: datetime
    
class ProcessedEmail(BaseModel):
    """Email after classification and summarization"""
    id: str
    sender: EmailStr
    sender_name: str
    subject: str
    body: str
    date: datetime
    category: str
    summary: str
    
class CategoryStats(BaseModel):
    """Statistics for a single category"""
    category: str
    count: int
    percentage: float
    
class Digest(BaseModel):
    """Complete email digest"""
    timestamp: datetime
    total_emails: int
    urgent_count: int
    categories: List[str]
    emails_by_category: dict[str, List[ProcessedEmail]]
    stats: List[CategoryStats]
    
class IMAPConfig(BaseModel):
    """IMAP server configuration"""
    server: str
    port: int
    email: EmailStr
    password: str
    use_ssl: bool = True
    
class LLMConfig(BaseModel):
    """LLM API configuration"""
    api_key: str
    model: str = "gpt-4"
    temperature: float = 0.3
    max_tokens: int = 150
    
class AppConfig(BaseModel):
    """Complete application configuration"""
    imap: IMAPConfig
    llm: LLMConfig
    telegram_enabled: bool = False
    telegram_bot_token: Optional[str] = None
    telegram_chat_id: Optional[str] = None
    auto_archive_enabled: bool = False
    archive_categories: List[str] = ["Low Priority", "Newsletters"]
    output_dir: str = "digest"
```

### Frontend Data Models

```typescript
export interface ProcessedEmail {
  id: string;
  sender: string;
  sender_name: string;
  subject: string;
  body: string;
  date: string;
  category: string;
  summary: string;
}

export interface CategoryStats {
  category: string;
  count: number;
  percentage: number;
}

export interface Digest {
  timestamp: string;
  total_emails: number;
  urgent_count: number;
  categories: string[];
  emails_by_category: Record<string, ProcessedEmail[]>;
  stats: CategoryStats[];
}

export interface DigestMetadata {
  id: string;
  filename: string;
  timestamp: string;
  email_count: number;
}

export type Theme = 'dark' | 'light';
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*


### Backend Properties

**Property 1: IMAP connection validation**
*For any* valid IMAP credentials, connecting to the mail server should succeed, and for any invalid credentials, connection should fail with an appropriate error.
**Validates: Requirements 1.1**

**Property 2: Complete email retrieval**
*For any* set of unread emails on the mail server, fetching should retrieve all unread emails without omission.
**Validates: Requirements 1.2**

**Property 3: Email field extraction completeness**
*For any* email message retrieved, parsing should extract all required fields (sender, subject, date, body) and include them in the resulting email object.
**Validates: Requirements 1.3**

**Property 4: LLM classification invocation**
*For any* email to be processed, the classification step should invoke the LLM with the email content.
**Validates: Requirements 2.1**

**Property 5: Category validity**
*For any* email classified, the assigned category should be one of the predefined valid categories (Work, Personal, Newsletters, Promotions, Urgent, Low Priority, Uncategorized).
**Validates: Requirements 2.2**

**Property 6: Email grouping correctness**
*For any* set of classified emails, grouping by category should result in all emails being present exactly once, organized under their assigned categories.
**Validates: Requirements 2.5**

**Property 7: LLM summarization invocation**
*For any* email to be processed, the summarization step should invoke the LLM with the email content.
**Validates: Requirements 3.1**

**Property 8: Summary length constraint**
*For any* summary generated by the LLM, the word count should not exceed 100 words.
**Validates: Requirements 3.2**

**Property 9: Processed email completeness**
*For any* email that has been classified and summarized, the resulting ProcessedEmail object should contain both the category and summary fields.
**Validates: Requirements 2.3, 3.3**

**Property 10: Digest completeness**
*For any* set of processed emails, the generated digest should include all emails without omission.
**Validates: Requirements 4.1**

**Property 11: Digest JSON serialization round-trip**
*For any* digest object, serializing to JSON and then deserializing should produce an equivalent digest object.
**Validates: Requirements 4.2**

**Property 12: Digest file generation**
*For any* digest generated, both a JSON file and a Markdown file should be created in the output directory.
**Validates: Requirements 4.2, 4.3**

**Property 13: Digest filename timestamp**
*For any* digest file saved, the filename should contain a timestamp that uniquely identifies when it was generated.
**Validates: Requirements 4.4**

**Property 14: Digest metadata completeness**
*For any* digest created, it should include all required metadata fields: total email count, category distribution, and generation timestamp.
**Validates: Requirements 4.5**

**Property 15: Configuration loading**
*For any* valid configuration file, loading should successfully parse and return a config object with all required fields (IMAP details, LLM credentials, user preferences).
**Validates: Requirements 5.1, 5.2, 5.3**

**Property 16: Conditional Telegram config loading**
*For any* configuration where Telegram notifications are enabled, the loaded config should include valid Telegram bot credentials.
**Validates: Requirements 5.5**

**Property 17: Telegram notification sending**
*For any* digest generated when Telegram notifications are enabled, a notification message should be sent to the configured chat.
**Validates: Requirements 6.1**

**Property 18: Telegram notification content**
*For any* Telegram notification sent, the message should include digest summary information (total emails, urgent count, categories).
**Validates: Requirements 6.2**

**Property 19: Telegram notification opt-out**
*For any* configuration where Telegram notifications are disabled, no Telegram API calls should be made during digest generation.
**Validates: Requirements 6.4**

**Property 20: Auto-archive execution**
*For any* set of emails where auto-archive is enabled, all emails in archive categories (Low Priority, Newsletters) should be moved to the archive folder.
**Validates: Requirements 7.1**

**Property 21: Archive read marking**
*For any* email that is archived, it should be marked as read on the mail server.
**Validates: Requirements 7.2**

**Property 22: Auto-archive opt-out**
*For any* configuration where auto-archive is disabled, no emails should be moved or have their state changed.
**Validates: Requirements 7.4**

**Property 23: CLI argument parsing**
*For any* valid command-line arguments provided, the script should correctly parse and apply them (e.g., custom config file path).
**Validates: Requirements 8.1**

**Property 24: Progress output**
*For any* execution of the backend script, progress messages should be emitted indicating the current processing stage.
**Validates: Requirements 8.2**

**Property 25: Successful exit code**
*For any* successful execution of the backend script, the exit code should be 0 and the digest file path should be displayed.
**Validates: Requirements 8.3**

**Property 26: Local filesystem storage**
*For any* data storage operation, files should be written only to the local filesystem, not to remote storage.
**Validates: Requirements 16.1**

**Property 27: HTTPS encryption for LLM calls**
*For any* API call to the LLM service, the connection should use HTTPS encryption.
**Validates: Requirements 16.2**

**Property 28: No unauthorized data transmission**
*For any* email processed, the content should only be transmitted to the configured LLM service and no other third parties.
**Validates: Requirements 16.5**

### Frontend Properties

**Property 29: Most recent digest loading**
*For any* set of digest files in the digest directory, the UI should load and display the one with the most recent timestamp.
**Validates: Requirements 9.1**

**Property 30: Category card rendering completeness**
*For any* digest displayed, the UI should render a category card for each category present in the digest.
**Validates: Requirements 9.2**

**Property 31: Category card content completeness**
*For any* category card rendered, it should display an icon, category name, and email count.
**Validates: Requirements 9.3**

**Property 32: Email item field completeness**
*For any* email displayed in the UI, it should show the sender, subject, summary, and timestamp.
**Validates: Requirements 9.4**

**Property 33: Category card toggle behavior**
*For any* category card, clicking it should toggle the visibility state of the emails within that category.
**Validates: Requirements 10.1**

**Property 34: Generate button triggers backend**
*For any* click on the "Generate Digest" button, the UI should trigger execution of the backend script.
**Validates: Requirements 10.2**

**Property 35: Loading state during backend execution**
*For any* period when the backend script is running, the UI should display a loading indicator and disable the generate button.
**Validates: Requirements 10.3**

**Property 36: Auto-refresh after backend completion**
*For any* successful completion of the backend script, the UI should automatically load and display the newly generated digest.
**Validates: Requirements 10.4**

**Property 37: Stats section rendering**
*For any* digest displayed, the UI should render a stats section containing total email count, urgent email count, and percentage distribution across categories.
**Validates: Requirements 11.1, 11.2, 11.3, 11.4**

**Property 38: Stats update on digest change**
*For any* change in the displayed digest, the stats section should update to reflect the new digest's data.
**Validates: Requirements 11.5**

**Property 39: Theme preference application**
*For any* saved theme preference in local storage, the UI should apply that theme when loading.
**Validates: Requirements 12.1**

**Property 40: Theme switching**
*For any* theme toggle action, all theme-dependent styles (colors, backgrounds, text) should switch to the selected theme.
**Validates: Requirements 12.2**

**Property 41: Theme persistence round-trip**
*For any* theme selection, saving to local storage and then reloading the UI should restore the same theme.
**Validates: Requirements 12.3, 12.4**

**Property 42: Past digest listing completeness**
*For any* set of digest files in the digest directory, the UI should list all of them in the digest selector.
**Validates: Requirements 13.1**

**Property 43: Past digest selection and loading**
*For any* past digest selected from the list, the UI should load and display that specific digest in the viewer.
**Validates: Requirements 13.2**

**Property 44: Digest timestamp display**
*For any* digest shown in the selector list, its generation timestamp should be displayed.
**Validates: Requirements 13.3**

**Property 45: Stats synchronization with selected digest**
*For any* digest switch, the stats section should display data that matches the currently selected digest.
**Validates: Requirements 13.4**

**Property 46: Responsive layout adaptation**
*For any* screen size change, the UI layout should adapt without requiring a page reload.
**Validates: Requirements 14.4**

**Property 47: Local data loading only**
*For any* data loading operation in the UI, data should be read only from local digest files, not from remote sources.
**Validates: Requirements 16.4**

## Error Handling

### Backend Error Handling

**IMAP Connection Errors:**
- Catch connection failures and provide clear error messages
- Distinguish between authentication failures, network issues, and server unavailability
- Exit gracefully with non-zero status code

**LLM API Errors:**
- Implement retry logic with exponential backoff for transient failures
- Fall back to default category ("Uncategorized") if classification fails
- Fall back to body preview (first 100 chars) if summarization fails
- Log all API errors with request context

**File System Errors:**
- Verify output directory exists before writing, create if missing
- Handle permission errors when writing digest files
- Provide clear error messages for disk space issues

**Configuration Errors:**
- Validate config file format and required fields on load
- Provide specific error messages for missing or invalid fields
- Exit early if critical configuration is missing

**Archive Errors:**
- Continue processing if individual archive operations fail
- Log failed archive attempts with email IDs
- Report count of successful vs failed archives

### Frontend Error Handling

**Digest Loading Errors:**
- Display user-friendly error message if digest file is corrupted
- Fall back to empty state if no digests are available
- Handle JSON parse errors gracefully

**Backend Execution Errors:**
- Capture and display stderr output from backend script
- Show error notification with actionable information
- Re-enable generate button after error

**Theme Persistence Errors:**
- Fall back to system preference if local storage is unavailable
- Handle quota exceeded errors for local storage

**File System Access Errors:**
- Display error if digest directory is not accessible
- Provide guidance on fixing permission issues

## Testing Strategy

### Unit Testing

**Backend Unit Tests:**
- Test email parsing with various email formats (plain text, HTML, multipart)
- Test category validation logic
- Test digest metadata calculation
- Test configuration loading with valid and invalid configs
- Test filename generation with timestamps
- Test Markdown formatting for digest output

**Frontend Unit Tests:**
- Test digest data parsing and validation
- Test category icon mapping
- Test timestamp formatting
- Test theme toggle logic
- Test digest selector filtering and sorting

### Property-Based Testing

**Property-Based Testing Library:**
- Backend: Use `hypothesis` for Python property-based testing
- Frontend: Use `fast-check` for TypeScript/JavaScript property-based testing

**Test Configuration:**
- Each property-based test should run a minimum of 100 iterations
- Use appropriate generators for email data, digests, and configurations
- Tag each test with the corresponding correctness property from this design document

**Backend Property Tests:**
- Generate random email objects and verify field extraction completeness
- Generate random sets of classified emails and verify grouping correctness
- Generate random digest objects and verify JSON serialization round-trip
- Generate random configurations and verify loading correctness
- Generate random category assignments and verify validity

**Frontend Property Tests:**
- Generate random digest data and verify UI rendering completeness
- Generate random theme preferences and verify persistence round-trip
- Generate random digest selections and verify stats synchronization
- Generate random screen sizes and verify responsive layout adaptation

### Integration Testing

**Backend Integration Tests:**
- Test full pipeline: fetch → classify → summarize → generate digest
- Test with mocked IMAP server and LLM API
- Verify digest files are created correctly
- Test Telegram notification integration (with mocked API)
- Test archive functionality (with mocked IMAP server)

**Frontend Integration Tests:**
- Test full user flow: load digest → view categories → toggle cards → switch digests
- Test generate button triggering backend and refreshing UI
- Test theme switching and persistence across page reloads
- Test responsive behavior at different breakpoints

**End-to-End Tests:**
- Test complete workflow: run backend script → UI loads digest → user interactions
- Verify data consistency between backend output and UI display
- Test error scenarios: backend failures, missing files, corrupted data

## Data Flow

### Backend Data Flow

```
1. Load Configuration
   config.yaml → AppConfig object

2. Fetch Emails
   IMAP Server → RawEmail[] list

3. Classify Emails
   RawEmail[] → LLM API → category labels → ProcessedEmail[] (partial)

4. Summarize Emails
   RawEmail[] → LLM API → summaries → ProcessedEmail[] (complete)

5. Generate Digest
   ProcessedEmail[] → Digest object → JSON file + Markdown file

6. Optional: Send Notification
   Digest → Telegram API → notification sent

7. Optional: Archive Emails
   ProcessedEmail[] (filtered) → IMAP Server → emails archived
```

### Frontend Data Flow

```
1. Load Available Digests
   digest/ directory → DigestMetadata[] list

2. Load Most Recent Digest
   digest_TIMESTAMP.json → Digest object → App state

3. Render UI
   Digest object → React components → DOM

4. User Interactions
   Click events → State updates → Re-render

5. Generate New Digest
   Button click → Execute backend script → Wait for completion → Reload digest

6. Theme Management
   Toggle event → Update state → Update CSS classes → Save to localStorage
```

### JSON Data Contract

**Digest JSON Structure:**
```json
{
  "timestamp": "2024-12-06T10:30:00Z",
  "total_emails": 42,
  "urgent_count": 3,
  "categories": ["Work", "Personal", "Newsletters", "Urgent"],
  "emails_by_category": {
    "Work": [
      {
        "id": "email_123",
        "sender": "boss@company.com",
        "sender_name": "Boss Name",
        "subject": "Q4 Planning Meeting",
        "body": "Full email body...",
        "date": "2024-12-06T09:15:00Z",
        "category": "Work",
        "summary": "Meeting scheduled for Q4 planning on Friday at 2pm. Please prepare budget proposals."
      }
    ],
    "Urgent": [...]
  },
  "stats": [
    {
      "category": "Work",
      "count": 15,
      "percentage": 35.7
    },
    {
      "category": "Personal",
      "count": 8,
      "percentage": 19.0
    }
  ]
}
```

**Configuration File Structure (config.yaml):**
```yaml
imap:
  server: imap.gmail.com
  port: 993
  email: user@gmail.com
  password: app_password_here
  use_ssl: true

llm:
  api_key: sk-...
  model: gpt-4
  temperature: 0.3
  max_tokens: 150

telegram:
  enabled: false
  bot_token: ""
  chat_id: ""

auto_archive:
  enabled: false
  categories:
    - Low Priority
    - Newsletters

output:
  directory: digest
```

## UI Specification

### Layout Structure

```
┌─────────────────────────────────────────────────────────────┐
│  Header                                          [🌙] Theme  │
│  Inbox Whisperer                                             │
│  [Digest Selector ▼]  [Generate Digest Button]              │
├─────────────────────────────────────────────────────────────┤
│  Stats Section                                               │
│  📊 Total: 42 emails  |  ⚠️ Urgent: 3  |  📈 Distribution   │
├─────────────────────────────────────────────────────────────┤
│  Category Cards Grid                                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ 💼 Work (15) │  │ 👤 Personal  │  │ 📰 Newsletter│      │
│  │ [Expanded]   │  │    (8)       │  │    (12)      │      │
│  │              │  │ [Collapsed]  │  │ [Collapsed]  │      │
│  │ • Email 1    │  └──────────────┘  └──────────────┘      │
│  │ • Email 2    │                                           │
│  │ • Email 3    │  ┌──────────────┐  ┌──────────────┐      │
│  └──────────────┘  │ ⚠️ Urgent (3)│  │ 📉 Low Pri   │      │
│                    │ [Collapsed]  │  │    (4)       │      │
│                    └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
```

### Styling Guidelines

**Color Palette (Light Mode):**
- Background: #FFFFFF
- Surface: #F8F9FA
- Primary: #3B82F6 (blue)
- Secondary: #6B7280 (gray)
- Urgent: #EF4444 (red)
- Success: #10B981 (green)
- Text: #1F2937
- Text Secondary: #6B7280

**Color Palette (Dark Mode):**
- Background: #111827
- Surface: #1F2937
- Primary: #60A5FA (lighter blue)
- Secondary: #9CA3AF (lighter gray)
- Urgent: #F87171 (lighter red)
- Success: #34D399 (lighter green)
- Text: #F9FAFB
- Text Secondary: #D1D5DB

**Typography:**
- Font Family: Inter, system-ui, sans-serif
- Heading: 24px, bold
- Subheading: 18px, semibold
- Body: 14px, regular
- Small: 12px, regular

**Spacing:**
- Container padding: 24px
- Card padding: 16px
- Element spacing: 8px, 16px, 24px (small, medium, large)
- Grid gap: 16px

**Components:**
- Border radius: 8px for cards, 4px for buttons
- Shadow: subtle drop shadow for cards (0 1px 3px rgba(0,0,0,0.1))
- Transitions: 200ms ease for hover and toggle effects

### Category Icons

- Work: 💼 (briefcase)
- Personal: 👤 (person)
- Newsletters: 📰 (newspaper)
- Promotions: 🏷️ (tag)
- Urgent: ⚠️ (warning)
- Low Priority: 📉 (chart decreasing)
- Uncategorized: 📁 (folder)

## CLI Command Usage

### Basic Usage

```bash
# Run with default config (config/config.yaml)
python src/backend/main.py

# Run with custom config file
python src/backend/main.py --config /path/to/config.yaml

# Display help
python src/backend/main.py --help

# Verbose output
python src/backend/main.py --verbose

# Dry run (fetch and classify but don't save or archive)
python src/backend/main.py --dry-run
```

### Example Output

```
[INFO] Loading configuration from config/config.yaml
[INFO] Connecting to IMAP server: imap.gmail.com:993
[INFO] Connected successfully
[INFO] Fetching unread emails...
[INFO] Found 42 unread emails
[INFO] Classifying emails... (0/42)
[INFO] Classifying emails... (21/42)
[INFO] Classifying emails... (42/42)
[INFO] Summarizing emails... (0/42)
[INFO] Summarizing emails... (21/42)
[INFO] Summarizing emails... (42/42)
[INFO] Generating digest...
[INFO] Saved digest to: digest/digest_20241206_103000.json
[INFO] Saved digest to: digest/digest_20241206_103000.md
[INFO] Sending Telegram notification...
[INFO] Notification sent successfully
[INFO] Archiving low-priority emails...
[INFO] Archived 16 emails
[INFO] Done! Processed 42 emails in 45.2 seconds
```

## Folder Structure

```
inbox-whisperer/
├── src/
│   ├── backend/
│   │   ├── __init__.py
│   │   ├── main.py                 # CLI entry point
│   │   ├── email_fetcher.py        # IMAP email fetching
│   │   ├── llm_classifier.py       # LLM-based classification
│   │   ├── summarizer.py           # LLM-based summarization
│   │   ├── digest_generator.py     # Digest creation and file output
│   │   ├── notification_service.py # Telegram notifications
│   │   ├── archive_service.py      # Email archiving
│   │   ├── config.py               # Configuration models
│   │   └── models.py               # Data models (Pydantic)
│   └── frontend/
│       ├── public/
│       │   └── index.html
│       ├── src/
│       │   ├── App.tsx             # Root component
│       │   ├── main.tsx            # Entry point
│       │   ├── components/
│       │   │   ├── DigestViewer.tsx
│       │   │   ├── CategoryCard.tsx
│       │   │   ├── EmailItem.tsx
│       │   │   ├── StatsSection.tsx
│       │   │   ├── ThemeToggle.tsx
│       │   │   └── DigestSelector.tsx
│       │   ├── hooks/
│       │   │   ├── useDigest.ts
│       │   │   ├── useTheme.ts
│       │   │   └── useBackendExecution.ts
│       │   ├── types/
│       │   │   └── digest.ts       # TypeScript interfaces
│       │   ├── utils/
│       │   │   ├── digestLoader.ts
│       │   │   └── formatters.ts
│       │   └── styles/
│       │       └── index.css       # Tailwind imports
│       ├── package.json
│       ├── vite.config.ts
│       ├── tailwind.config.js
│       └── tsconfig.json
├── digest/                         # Generated digest files
│   ├── digest_20241206_103000.json
│   ├── digest_20241206_103000.md
│   └── ...
├── config/
│   ├── config.yaml                 # Main configuration
│   └── config.example.yaml         # Example configuration
├── tests/
│   ├── backend/
│   │   ├── test_email_fetcher.py
│   │   ├── test_llm_classifier.py
│   │   ├── test_summarizer.py
│   │   ├── test_digest_generator.py
│   │   ├── property_tests/         # Property-based tests
│   │   │   ├── test_properties_backend.py
│   │   │   └── generators.py       # Hypothesis generators
│   │   └── integration/
│   │       └── test_full_pipeline.py
│   └── frontend/
│       ├── components/
│       │   ├── DigestViewer.test.tsx
│       │   ├── CategoryCard.test.tsx
│       │   └── ...
│       └── property_tests/         # Property-based tests
│           └── digest.properties.test.ts
├── requirements.txt                # Python dependencies
├── README.md
└── .gitignore
```

## Implementation Notes

### Backend Implementation Priorities

1. Start with core email fetching and parsing
2. Implement LLM integration for classification and summarization
3. Build digest generation with JSON and Markdown output
4. Add optional features (Telegram, auto-archive) last
5. Implement comprehensive error handling throughout

### Frontend Implementation Priorities

1. Set up React + Vite + Tailwind project structure
2. Implement digest loading and parsing
3. Build core UI components (DigestViewer, CategoryCard, EmailItem)
4. Add interactivity (toggle, theme switching)
5. Implement stats section and past digest viewing
6. Add backend execution integration
7. Polish responsive design and styling

### LLM Considerations

- Use structured output or JSON mode if available to ensure consistent category responses
- Implement token counting to avoid exceeding context limits with large emails
- Consider batching requests to reduce API calls and costs
- Cache classifications for identical email content (optional optimization)

### Security Considerations

- Store config.yaml outside version control (add to .gitignore)
- Use environment variables for sensitive credentials as alternative to config file
- Implement rate limiting for LLM API calls to prevent abuse
- Validate all user inputs in CLI arguments
- Sanitize email content before displaying in UI to prevent XSS

### Performance Optimizations

- Use asyncio for parallel LLM API calls
- Implement connection pooling for IMAP
- Lazy load past digests in UI (only load when selected)
- Use React.memo for expensive components
- Implement virtual scrolling for large email lists (if needed)
