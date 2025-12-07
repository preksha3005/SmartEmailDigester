# Requirements Document

## Introduction

Inbox Whisperer is a lazy-automation tool that generates a clean, one-page TL;DR of all unread emails. The system consists of a Python backend script that fetches, classifies, and summarizes emails using an LLM, and a React-based UI dashboard that displays the digest in a beautiful, user-friendly format. The tool aims to help users quickly understand their inbox without reading every email individually.

## Glossary

- **Backend Script**: The Python application that fetches emails via IMAP, processes them using an LLM, and generates digest outputs
- **UI Dashboard**: The React-based web interface that displays email digests and provides user interaction
- **Email Digest**: A structured summary of unread emails organized by category
- **LLM**: Large Language Model used for email classification and summarization
- **IMAP**: Internet Message Access Protocol used to fetch emails from mail servers
- **Category**: A classification label assigned to emails (e.g., Work, Personal, Newsletters, Urgent)
- **Digest Viewer**: The UI component that displays the generated email digest
- **Category Card**: A UI component that displays emails grouped by category
- **Stats Section**: A UI component showing email distribution and urgency metrics

## Requirements

### Requirement 1: Email Fetching

**User Story:** As a user, I want the system to fetch my unread emails from my inbox, so that I can process all new messages without manual retrieval.

#### Acceptance Criteria

1. WHEN the Backend Script is executed, THE Backend Script SHALL connect to the mail server via IMAP using provided credentials
2. WHEN connected to the mail server, THE Backend Script SHALL retrieve all unread emails from the inbox folder
3. WHEN retrieving emails, THE Backend Script SHALL extract the sender, subject, date, and body content for each email
4. IF the IMAP connection fails, THEN THE Backend Script SHALL log the error and terminate with a clear error message
5. WHEN email fetching completes, THE Backend Script SHALL return a list of email objects containing all extracted fields

### Requirement 2: Email Classification

**User Story:** As a user, I want my emails automatically classified into meaningful categories, so that I can quickly understand the types of messages I received.

#### Acceptance Criteria

1. WHEN the Backend Script processes an email, THE Backend Script SHALL send the email content to the LLM for classification
2. WHEN the LLM classifies an email, THE Backend Script SHALL assign one category label from a predefined set (Work, Personal, Newsletters, Promotions, Urgent, Low Priority)
3. WHEN classification completes, THE Backend Script SHALL store the category label with the email object
4. IF the LLM fails to classify an email, THEN THE Backend Script SHALL assign a default category of "Uncategorized"
5. WHEN all emails are classified, THE Backend Script SHALL group emails by their assigned categories

### Requirement 3: Email Summarization

**User Story:** As a user, I want each email summarized into a brief description, so that I can understand the content without reading the full message.

#### Acceptance Criteria

1. WHEN the Backend Script processes an email, THE Backend Script SHALL send the email content to the LLM for summarization
2. WHEN the LLM generates a summary, THE Backend Script SHALL limit the summary to a maximum of 100 words
3. WHEN summarization completes, THE Backend Script SHALL store the summary text with the email object
4. IF the LLM fails to summarize an email, THEN THE Backend Script SHALL use the first 100 characters of the email body as a fallback summary
5. WHEN generating summaries, THE Backend Script SHALL preserve key information such as action items, deadlines, and important names

### Requirement 4: Digest Generation

**User Story:** As a user, I want a structured digest of all my emails, so that I can review everything in one organized view.

#### Acceptance Criteria

1. WHEN all emails are processed, THE Backend Script SHALL generate an Email Digest containing all categorized and summarized emails
2. WHEN generating the Email Digest, THE Backend Script SHALL save the digest as a JSON file in the digest directory
3. WHEN generating the Email Digest, THE Backend Script SHALL save the digest as a Markdown file in the digest directory
4. WHEN saving digest files, THE Backend Script SHALL include a timestamp in the filename to distinguish between different digest runs
5. WHEN the Email Digest is created, THE Backend Script SHALL include metadata such as total email count, category distribution, and generation timestamp

### Requirement 5: Configuration Management

**User Story:** As a user, I want to configure the system with my email credentials and preferences, so that I can customize the tool to my needs without modifying code.

#### Acceptance Criteria

1. WHEN the Backend Script starts, THE Backend Script SHALL read configuration from a config file in the config directory
2. WHEN reading configuration, THE Backend Script SHALL load IMAP server details, email credentials, and LLM API keys
3. WHEN reading configuration, THE Backend Script SHALL load user preferences such as category definitions and notification settings
4. IF the config file is missing or invalid, THEN THE Backend Script SHALL terminate with a clear error message indicating the configuration issue
5. WHERE the user enables Telegram notifications, THE Backend Script SHALL load Telegram bot credentials from the config file

### Requirement 6: Optional Telegram Notification

**User Story:** As a user, I want to receive a Telegram notification when my digest is ready, so that I can be alerted without checking manually.

#### Acceptance Criteria

1. WHERE Telegram notifications are enabled in configuration, THE Backend Script SHALL send a notification message to the configured Telegram chat
2. WHEN sending a Telegram notification, THE Backend Script SHALL include a summary of the digest (total emails, urgent count, categories)
3. IF the Telegram API call fails, THEN THE Backend Script SHALL log the error but continue execution without terminating
4. WHERE Telegram notifications are disabled, THE Backend Script SHALL skip notification sending entirely

### Requirement 7: Optional Email Auto-Archive

**User Story:** As a user, I want low-priority emails automatically archived, so that my inbox stays clean without manual effort.

#### Acceptance Criteria

1. WHERE auto-archive is enabled in configuration, THE Backend Script SHALL move emails classified as "Low Priority" or "Newsletters" to an archive folder
2. WHEN archiving emails, THE Backend Script SHALL mark the emails as read on the mail server
3. IF the archive operation fails for any email, THEN THE Backend Script SHALL log the error and continue processing remaining emails
4. WHERE auto-archive is disabled, THE Backend Script SHALL leave all emails in their original state

### Requirement 8: CLI Interface

**User Story:** As a user, I want to run the digest generation from the command line, so that I can integrate it into my workflow or schedule it.

#### Acceptance Criteria

1. WHEN the user executes the Backend Script from the command line, THE Backend Script SHALL accept optional arguments for config file path
2. WHEN the Backend Script runs, THE Backend Script SHALL display progress messages indicating current processing stage
3. WHEN the Backend Script completes successfully, THE Backend Script SHALL exit with status code 0 and display the digest file path
4. IF the Backend Script encounters an error, THEN THE Backend Script SHALL exit with a non-zero status code and display the error message
5. WHEN the user provides a help flag, THE Backend Script SHALL display usage information and available command-line options

### Requirement 9: UI Dashboard Display

**User Story:** As a user, I want to view my email digest in a beautiful web interface, so that I can review my emails in a pleasant and organized manner.

#### Acceptance Criteria

1. WHEN the UI Dashboard loads, THE UI Dashboard SHALL display the most recent Email Digest from the digest directory
2. WHEN displaying the digest, THE UI Dashboard SHALL render Category Cards for each email category
3. WHEN rendering Category Cards, THE UI Dashboard SHALL display an appropriate icon, category name, and email count for each category
4. WHEN displaying emails within a category, THE UI Dashboard SHALL show the sender, subject, summary, and timestamp for each email
5. WHEN the digest contains no emails, THE UI Dashboard SHALL display a message indicating the inbox is empty

### Requirement 10: UI Interactivity

**User Story:** As a user, I want to interact with the digest view, so that I can focus on relevant information and hide details I don't need.

#### Acceptance Criteria

1. WHEN the user clicks on a Category Card, THE UI Dashboard SHALL toggle the visibility of emails within that category
2. WHEN the user clicks the "Generate Digest" button, THE UI Dashboard SHALL trigger the Backend Script execution
3. WHEN the Backend Script is running, THE UI Dashboard SHALL display a loading indicator and disable the generate button
4. WHEN the Backend Script completes, THE UI Dashboard SHALL automatically refresh to display the new digest
5. IF the Backend Script fails, THEN THE UI Dashboard SHALL display an error message with details

### Requirement 11: UI Stats Display

**User Story:** As a user, I want to see statistics about my emails, so that I can understand my inbox patterns at a glance.

#### Acceptance Criteria

1. WHEN the UI Dashboard displays a digest, THE UI Dashboard SHALL render a Stats Section showing email distribution by category
2. WHEN rendering the Stats Section, THE UI Dashboard SHALL display the total number of emails processed
3. WHEN rendering the Stats Section, THE UI Dashboard SHALL highlight the count of urgent emails
4. WHEN rendering the Stats Section, THE UI Dashboard SHALL show the percentage distribution across categories
5. WHEN the digest updates, THE UI Dashboard SHALL update the Stats Section to reflect the new data

### Requirement 12: UI Theme Support

**User Story:** As a user, I want to switch between dark and light modes, so that I can use the dashboard comfortably in different lighting conditions.

#### Acceptance Criteria

1. WHEN the UI Dashboard loads, THE UI Dashboard SHALL apply the user's preferred theme (dark or light mode)
2. WHEN the user toggles the theme, THE UI Dashboard SHALL switch all colors, backgrounds, and text to the selected theme
3. WHEN the theme changes, THE UI Dashboard SHALL persist the preference to browser local storage
4. WHEN the UI Dashboard loads subsequently, THE UI Dashboard SHALL restore the saved theme preference
5. WHEN rendering in dark mode, THE UI Dashboard SHALL use high-contrast colors that maintain readability

### Requirement 13: Past Digest Viewing

**User Story:** As a user, I want to view past digests, so that I can review previous email summaries and track historical patterns.

#### Acceptance Criteria

1. WHEN the UI Dashboard loads, THE UI Dashboard SHALL list all available digest files from the digest directory
2. WHEN the user selects a past digest, THE UI Dashboard SHALL load and display that digest in the Digest Viewer
3. WHEN displaying past digests, THE UI Dashboard SHALL show the generation timestamp for each digest
4. WHEN switching between digests, THE UI Dashboard SHALL update the Stats Section to reflect the selected digest's data
5. WHEN no past digests exist, THE UI Dashboard SHALL display a message prompting the user to generate the first digest

### Requirement 14: UI Responsiveness

**User Story:** As a user, I want the dashboard to work well on different screen sizes, so that I can use it on my laptop, tablet, or phone.

#### Acceptance Criteria

1. WHEN the UI Dashboard renders on a desktop screen, THE UI Dashboard SHALL display Category Cards in a multi-column grid layout
2. WHEN the UI Dashboard renders on a tablet screen, THE UI Dashboard SHALL adjust to a two-column layout
3. WHEN the UI Dashboard renders on a mobile screen, THE UI Dashboard SHALL display Category Cards in a single-column layout
4. WHEN the screen size changes, THE UI Dashboard SHALL adapt the layout without requiring a page reload
5. WHEN rendering on any screen size, THE UI Dashboard SHALL maintain readability and usability of all interactive elements

### Requirement 15: Performance

**User Story:** As a user, I want the system to process my emails quickly, so that I don't have to wait long for my digest.

#### Acceptance Criteria

1. WHEN the Backend Script processes emails, THE Backend Script SHALL complete fetching within 10 seconds for up to 100 emails
2. WHEN the Backend Script calls the LLM, THE Backend Script SHALL process classification and summarization in parallel where possible
3. WHEN the UI Dashboard loads a digest, THE UI Dashboard SHALL render the complete view within 2 seconds
4. WHEN the user interacts with the UI Dashboard, THE UI Dashboard SHALL respond to clicks and toggles within 100 milliseconds
5. WHEN the Backend Script generates output files, THE Backend Script SHALL write JSON and Markdown files within 1 second

### Requirement 16: Privacy and Security

**User Story:** As a user, I want my email data kept private and secure, so that my sensitive information is protected.

#### Acceptance Criteria

1. WHEN the Backend Script stores email data, THE Backend Script SHALL save files only to the local filesystem
2. WHEN the Backend Script sends data to the LLM, THE Backend Script SHALL use encrypted HTTPS connections
3. WHEN the config file contains credentials, THE Backend Script SHALL require file permissions that prevent unauthorized access
4. WHEN the UI Dashboard displays emails, THE UI Dashboard SHALL load data only from local digest files
5. WHEN the system processes emails, THE Backend Script SHALL not transmit email content to any third party except the configured LLM service
