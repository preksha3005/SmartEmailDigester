# Implementation Plan

- [x] 1. Set up project structure and dependencies





  - Create folder structure for backend (src/backend) and frontend (src/frontend)
  - Create digest, config, and tests directories
  - Set up Python virtual environment and install dependencies (imaplib, pydantic, python-dotenv, openai, python-telegram-bot, hypothesis)
  - Initialize React + Vite + Tailwind project in src/frontend
  - Install frontend dependencies (react, react-icons, date-fns, fast-check)
  - Create .gitignore file
  - _Requirements: 5.1, 8.1_

- [ ] 2. Implement backend data models and configuration





  - [x] 2.1 Create Pydantic models for data structures


    - Write RawEmail, ProcessedEmail, Digest, CategoryStats models in models.py
    - Write IMAPConfig, LLMConfig, AppConfig models in config.py
    - Add validation rules for email addresses, required fields, and constraints
    - _Requirements: 1.3, 2.2, 4.5_
  - [ ]* 2.2 Write property test for data model validation
    - **Property 5: Category validity**
    - **Validates: Requirements 2.2**
  - [x] 2.3 Implement configuration loading


    - Write config loader that reads YAML file
    - Validate all required fields are present
    - Handle missing or invalid config with clear error messages
    - _Requirements: 5.1, 5.2, 5.3, 5.4_
  - [ ]* 2.4 Write property test for configuration loading
    - **Property 15: Configuration loading**
    - **Validates: Requirements 5.1, 5.2, 5.3**
  - [ ]* 2.5 Write property test for conditional Telegram config
    - **Property 16: Conditional Telegram config loading**
    - **Validates: Requirements 5.5**

- [x] 3. Implement email fetching module





  - [x] 3.1 Create EmailFetcher class with IMAP connection


    - Implement connect() method with SSL support
    - Implement disconnect() method
    - Handle connection errors with clear messages
    - _Requirements: 1.1, 1.4_
  - [ ]* 3.2 Write property test for IMAP connection validation
    - **Property 1: IMAP connection validation**
    - **Validates: Requirements 1.1**
  - [x] 3.3 Implement email retrieval and parsing

    - Implement fetch_unread_emails() to search for UNSEEN emails
    - Parse email messages to extract sender, subject, date, body
    - Return list of RawEmail objects
    - _Requirements: 1.2, 1.3, 1.5_
  - [ ]* 3.4 Write property test for complete email retrieval
    - **Property 2: Complete email retrieval**
    - **Validates: Requirements 1.2**
  - [ ]* 3.5 Write property test for email field extraction
    - **Property 3: Email field extraction completeness**
    - **Validates: Requirements 1.3**

- [x] 4. Implement LLM classification module





  - [x] 4.1 Create LLMClassifier class


    - Initialize with API key and model configuration
    - Implement classify_email() method with prompt engineering
    - Implement classify_batch() for parallel processing
    - Handle API errors with fallback to "Uncategorized"
    - _Requirements: 2.1, 2.2, 2.4_
  - [ ]* 4.2 Write property test for LLM classification invocation
    - **Property 4: LLM classification invocation**
    - **Validates: Requirements 2.1**
  - [ ]* 4.3 Write property test for category validity
    - **Property 5: Category validity**
    - **Validates: Requirements 2.2**
  - [x] 4.4 Implement email grouping by category


    - Create function to group ProcessedEmail objects by category
    - Ensure all emails are included exactly once
    - _Requirements: 2.5_
  - [ ]* 4.5 Write property test for email grouping correctness
    - **Property 6: Email grouping correctness**
    - **Validates: Requirements 2.5**

- [x] 5. Implement LLM summarization module




  - [x] 5.1 Create Summarizer class


    - Initialize with API key and model configuration
    - Implement summarize_email() method with prompt engineering
    - Implement summarize_batch() for parallel processing
    - Handle API errors with fallback to body preview
    - Enforce 100-word limit
    - _Requirements: 3.1, 3.2, 3.4_
  - [ ]* 5.2 Write property test for LLM summarization invocation
    - **Property 7: LLM summarization invocation**
    - **Validates: Requirements 3.1**
  - [ ]* 5.3 Write property test for summary length constraint
    - **Property 8: Summary length constraint**
    - **Validates: Requirements 3.2**
  - [ ]* 5.4 Write property test for processed email completeness
    - **Property 9: Processed email completeness**
    - **Validates: Requirements 2.3, 3.3**

- [x] 6. Implement digest generation module





  - [x] 6.1 Create DigestGenerator class


    - Implement generate_digest() to create Digest object from ProcessedEmail list
    - Calculate metadata (total count, urgent count, category stats)
    - Group emails by category
    - _Requirements: 4.1, 4.5_
  - [ ]* 6.2 Write property test for digest completeness
    - **Property 10: Digest completeness**
    - **Validates: Requirements 4.1**
  - [ ]* 6.3 Write property test for digest metadata completeness
    - **Property 14: Digest metadata completeness**
    - **Validates: Requirements 4.5**
  - [x] 6.4 Implement JSON and Markdown file output


    - Implement save_json() to write digest as JSON file
    - Implement save_markdown() to write digest as formatted Markdown
    - Generate filenames with timestamps
    - Create output directory if it doesn't exist
    - _Requirements: 4.2, 4.3, 4.4_
  - [ ]* 6.5 Write property test for digest JSON serialization round-trip
    - **Property 11: Digest JSON serialization round-trip**
    - **Validates: Requirements 4.2**
  - [ ]* 6.6 Write property test for digest file generation
    - **Property 12: Digest file generation**
    - **Validates: Requirements 4.2, 4.3**
  - [ ]* 6.7 Write property test for digest filename timestamp
    - **Property 13: Digest filename timestamp**
    - **Validates: Requirements 4.4**

- [x] 7. Implement optional notification service




  - [x] 7.1 Create NotificationService class


    - Initialize with Telegram bot token and chat ID
    - Implement send_digest_notification() method
    - Format notification message with digest summary
    - Handle API failures gracefully (log but don't crash)
    - _Requirements: 6.1, 6.2, 6.3_
  - [ ]* 7.2 Write property test for Telegram notification sending
    - **Property 17: Telegram notification sending**
    - **Validates: Requirements 6.1**
  - [ ]* 7.3 Write property test for Telegram notification content
    - **Property 18: Telegram notification content**
    - **Validates: Requirements 6.2**
  - [ ]* 7.4 Write property test for Telegram notification opt-out
    - **Property 19: Telegram notification opt-out**
    - **Validates: Requirements 6.4**

- [x] 8. Implement optional archive service





  - [x] 8.1 Create ArchiveService class


    - Initialize with IMAP connection
    - Implement archive_emails() to move emails to archive folder
    - Mark archived emails as read
    - Handle individual failures gracefully
    - _Requirements: 7.1, 7.2, 7.3_
  - [ ]* 8.2 Write property test for auto-archive execution
    - **Property 20: Auto-archive execution**
    - **Validates: Requirements 7.1**
  - [ ]* 8.3 Write property test for archive read marking
    - **Property 21: Archive read marking**
    - **Validates: Requirements 7.2**
  - [ ]* 8.4 Write property test for auto-archive opt-out
    - **Property 22: Auto-archive opt-out**
    - **Validates: Requirements 7.4**

- [x] 9. Implement CLI interface and main orchestration




  - [x] 9.1 Create main.py with CLI argument parsing


    - Use argparse for command-line arguments (--config, --help, --verbose, --dry-run)
    - Display help information
    - _Requirements: 8.1, 8.5_
  - [ ]* 9.2 Write property test for CLI argument parsing
    - **Property 23: CLI argument parsing**
    - **Validates: Requirements 8.1**
  - [x] 9.3 Implement main orchestration logic

    - Load configuration
    - Fetch emails using EmailFetcher
    - Classify emails using LLMClassifier
    - Summarize emails using Summarizer
    - Generate digest using DigestGenerator
    - Optionally send notification
    - Optionally archive emails
    - Display progress messages throughout
    - Exit with appropriate status codes
    - _Requirements: 8.2, 8.3, 8.4_
  - [ ]* 9.4 Write property test for progress output
    - **Property 24: Progress output**
    - **Validates: Requirements 8.2**
  - [ ]* 9.5 Write property test for successful exit code
    - **Property 25: Successful exit code**
    - **Validates: Requirements 8.3**

- [x] 10. Implement backend security and privacy features





  - [x] 10.1 Add local filesystem storage validation


    - Verify all file writes are to local paths only
    - Prevent remote storage operations
    - _Requirements: 16.1_
  - [ ]* 10.2 Write property test for local filesystem storage
    - **Property 26: Local filesystem storage**
    - **Validates: Requirements 16.1**
  - [x] 10.3 Add HTTPS encryption for LLM calls


    - Ensure all LLM API calls use HTTPS
    - Validate SSL certificates
    - _Requirements: 16.2_
  - [ ]* 10.4 Write property test for HTTPS encryption
    - **Property 27: HTTPS encryption for LLM calls**
    - **Validates: Requirements 16.2**
  - [x] 10.5 Add data transmission validation


    - Verify email content only sent to configured LLM service
    - Log all network operations for audit
    - _Requirements: 16.5_
  - [ ]* 10.6 Write property test for unauthorized data transmission
    - **Property 28: No unauthorized data transmission**
    - **Validates: Requirements 16.5**

- [x] 11. Create example configuration and documentation





  - Create config.example.yaml with placeholder values
  - Add comments explaining each configuration option
  - Create README.md with setup instructions and usage examples
  - Document CLI commands and options
  - _Requirements: 5.1, 8.1_

- [x] 12. Backend checkpoint - Ensure all tests pass




  - Ensure all tests pass, ask the user if questions arise.

- [x] 13. Set up frontend project structure





  - [x] 13.1 Initialize React + Vite project


    - Set up Vite configuration
    - Configure Tailwind CSS
    - Set up TypeScript configuration
    - Create basic folder structure (components, hooks, types, utils, styles)
    - _Requirements: 9.1_
  - [x] 13.2 Create TypeScript type definitions


    - Define ProcessedEmail, Digest, CategoryStats, DigestMetadata interfaces
    - Define Theme type
    - _Requirements: 9.1, 12.1_

- [x] 14. Implement digest loading utilities






  - [x] 14.1 Create digest loader utility



    - Implement function to read digest directory
    - Implement function to parse JSON digest files
    - Implement function to get most recent digest
    - Handle file read errors gracefully
    - _Requirements: 9.1, 13.1_
  - [ ]* 14.2 Write property test for most recent digest loading
    - **Property 29: Most recent digest loading**
    - **Validates: Requirements 9.1**
  - [ ]* 14.3 Write property test for past digest listing completeness
    - **Property 42: Past digest listing completeness**
    - **Validates: Requirements 13.1**

- [x] 15. Implement core UI components





  - [x] 15.1 Create EmailItem component


    - Display sender, subject, summary, timestamp
    - Format timestamp using date-fns
    - Apply Tailwind styling
    - _Requirements: 9.4_
  - [ ]* 15.2 Write property test for email item field completeness
    - **Property 32: Email item field completeness**
    - **Validates: Requirements 9.4**
  - [x] 15.3 Create CategoryCard component


    - Display category icon, name, and email count
    - Implement collapsible email list
    - Handle toggle click events
    - Render EmailItem components for each email
    - Apply Tailwind styling with smooth transitions
    - _Requirements: 9.2, 9.3, 10.1_
  - [ ]* 15.4 Write property test for category card rendering completeness
    - **Property 30: Category card rendering completeness**
    - **Validates: Requirements 9.2**
  - [ ]* 15.5 Write property test for category card content completeness
    - **Property 31: Category card content completeness**
    - **Validates: Requirements 9.3**
  - [ ]* 15.6 Write property test for category card toggle behavior
    - **Property 33: Category card toggle behavior**
    - **Validates: Requirements 10.1**

- [x] 16. Implement stats section component




  - [x] 16.1 Create StatsSection component

    - Display total email count
    - Highlight urgent email count
    - Show percentage distribution across categories
    - Use visual indicators (icons, colors)
    - Apply Tailwind styling
    - _Requirements: 11.1, 11.2, 11.3, 11.4_
  - [ ]* 16.2 Write property test for stats section rendering
    - **Property 37: Stats section rendering**
    - **Validates: Requirements 11.1, 11.2, 11.3, 11.4**
  - [ ]* 16.3 Write property test for stats update on digest change
    - **Property 38: Stats update on digest change**
    - **Validates: Requirements 11.5**

- [x] 17. Implement theme management





  - [x] 17.1 Create useTheme custom hook


    - Load theme preference from localStorage
    - Provide theme state and toggle function
    - Save theme changes to localStorage
    - _Requirements: 12.1, 12.3, 12.4_
  - [ ]* 17.2 Write property test for theme preference application
    - **Property 39: Theme preference application**
    - **Validates: Requirements 12.1**
  - [ ]* 17.3 Write property test for theme persistence round-trip
    - **Property 41: Theme persistence round-trip**
    - **Validates: Requirements 12.3, 12.4**
  - [x] 17.2 Create ThemeToggle component


    - Display theme toggle button (sun/moon icon)
    - Call theme toggle function on click
    - Apply appropriate styling for current theme
    - _Requirements: 12.2_
  - [ ]* 17.4 Write property test for theme switching
    - **Property 40: Theme switching**
    - **Validates: Requirements 12.2**
  - [x] 17.3 Implement theme CSS classes


    - Define dark mode color palette in Tailwind config
    - Apply theme classes to all components
    - Ensure high contrast in dark mode
    - _Requirements: 12.2, 12.5_

- [x] 18. Implement digest selector component




  - [x] 18.1 Create DigestSelector component


    - Display dropdown of available digests
    - Show timestamp for each digest
    - Handle selection change events
    - Highlight currently selected digest
    - _Requirements: 13.1, 13.2, 13.3_
  - [ ]* 18.2 Write property test for past digest selection and loading
    - **Property 43: Past digest selection and loading**
    - **Validates: Requirements 13.2**
  - [ ]* 18.3 Write property test for digest timestamp display
    - **Property 44: Digest timestamp display**
    - **Validates: Requirements 13.3**
  - [ ]* 18.4 Write property test for stats synchronization
    - **Property 45: Stats synchronization with selected digest**
    - **Validates: Requirements 13.4**

- [x] 19. Implement main DigestViewer component







  - [x] 19.1 Create DigestViewer component

    - Render header with digest timestamp
    - Render Generate Digest button
    - Render StatsSection
    - Render grid of CategoryCard components
    - Handle empty digest state
    - Apply responsive grid layout
    - _Requirements: 9.1, 9.2, 9.5_

- [x] 20. Implement backend execution integration





  - [x] 20.1 Create useBackendExecution custom hook


    - Provide function to trigger backend script execution
    - Track execution status (idle, running, success, error)
    - Capture stdout and stderr from backend process
    - Return execution results
    - _Requirements: 10.2, 10.3_
  - [ ]* 20.2 Write property test for generate button triggering backend
    - **Property 34: Generate button triggers backend**
    - **Validates: Requirements 10.2**
  - [ ]* 20.3 Write property test for loading state during execution
    - **Property 35: Loading state during backend execution**
    - **Validates: Requirements 10.3**
  - [x] 20.2 Integrate backend execution in DigestViewer


    - Wire Generate Digest button to backend execution
    - Display loading indicator during execution
    - Disable button while running
    - Show error message if execution fails
    - Automatically refresh digest after successful execution
    - _Requirements: 10.2, 10.3, 10.4, 10.5_
  - [ ]* 20.4 Write property test for auto-refresh after completion
    - **Property 36: Auto-refresh after backend completion**
    - **Validates: Requirements 10.4**

- [x] 21. Implement App root component




  - [x] 21.1 Create App component

    - Set up state for current digest and available digests
    - Integrate useTheme hook
    - Load initial digest on mount
    - Render ThemeToggle in header
    - Render DigestSelector
    - Render DigestViewer
    - Apply theme classes to root element
    - _Requirements: 9.1, 12.1, 13.1_

- [x] 22. Implement responsive design





  - [x] 22.1 Add responsive breakpoints to Tailwind config

    - Configure mobile, tablet, desktop breakpoints
    - _Requirements: 14.1, 14.2, 14.3_
  - [x] 22.2 Apply responsive classes to components


    - CategoryCard grid: multi-column on desktop, two-column on tablet, single-column on mobile
    - Adjust padding and spacing for smaller screens
    - Ensure touch-friendly tap targets on mobile
    - _Requirements: 14.1, 14.2, 14.3, 14.4_
  - [ ]* 22.3 Write property test for responsive layout adaptation
    - **Property 46: Responsive layout adaptation**
    - **Validates: Requirements 14.4**

- [x] 23. Implement frontend security features





  - [x] 23.1 Add local data loading validation


    - Verify all data loads are from local digest files
    - Prevent remote data fetching
    - _Requirements: 16.4_
  - [ ]* 23.2 Write property test for local data loading only
    - **Property 47: Local data loading only**
    - **Validates: Requirements 16.4**
  - [x] 23.2 Add XSS protection


    - Sanitize email content before rendering
    - Use React's built-in XSS protection
    - Avoid dangerouslySetInnerHTML
    - _Requirements: 16.4_

n- [x] 24. Polish UI styling and animations





  - Add hover effects to interactive elements
  - Implement smooth transitions for theme switching
  - Add loading animations for backend execution
  - Ensure consistent spacing and alignment
  - Test color contrast for accessibility
  - _Requirements: 9.1, 12.2, 14.5_

- [x] 25. Frontend checkpoint - Ensure all tests pass





  - Ensure all tests pass, ask the user if questions arise.

- [x] 26. Create frontend build configuration





  - Configure Vite build settings for production
  - Set up environment variables for backend script path
  - Create build script in package.json
  - Test production build
  - _Requirements: 9.1_

- [x] 27. Final integration testing and documentation





  - [ ]* 27.1 Write integration tests for full backend pipeline
    - Test fetch → classify → summarize → generate digest flow
    - Test with mocked IMAP and LLM services
  - [ ]* 27.2 Write integration tests for full frontend flow
    - Test load digest → view categories → toggle cards → switch digests
    - Test generate button → backend execution → UI refresh
  - [x] 27.3 Update README with complete setup and usage instructions


    - Document installation steps for backend and frontend
    - Provide example configuration
    - Document CLI usage
    - Add screenshots of UI
    - Include troubleshooting section
  - [x] 27.4 Create example digest files for testing


    - Generate sample digest JSON files
    - Place in digest directory for UI testing



- [x] 28. Final checkpoint - Ensure all tests pass



  - Ensure all tests pass, ask the user if questions arise.
