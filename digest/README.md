# Example Digest Files

This directory contains example email digest files for testing and demonstration purposes.

## Available Example Digests

### 1. `digest_20241201_090000.json` - Balanced Mix
- **Total Emails:** 12
- **Urgent Count:** 2
- **Categories:** Work (3), Personal (2), Urgent (2), Newsletters (2), Promotions (2), Low Priority (2)
- **Use Case:** General testing with balanced distribution across all categories

### 2. `digest_20241203_140000.json` - High Volume
- **Total Emails:** 25
- **Urgent Count:** 5
- **Categories:** Work (5), Urgent (5), Newsletters (4), Personal (3), Promotions (3), Low Priority (3), Uncategorized (1)
- **Use Case:** Testing UI with larger datasets and multiple urgent items

### 3. `digest_20241204_160000.json` - Work-Heavy
- **Total Emails:** 18
- **Urgent Count:** 7
- **Categories:** Urgent (7), Work (6), Low Priority (5)
- **Use Case:** Testing high-urgency scenarios and work-focused inbox

### 4. `digest_20241205_080000.json` - Light Load
- **Total Emails:** 3
- **Urgent Count:** 0
- **Categories:** Newsletters (2), Personal (1)
- **Use Case:** Testing minimal data scenarios and edge cases

### 5. `digest_20251206_180004.json` - Original Example
- **Total Emails:** 5
- **Urgent Count:** 1
- **Categories:** Work (1), Personal (1), Urgent (1), Newsletters (1), Promotions (1)
- **Use Case:** Simple example with one email per category

## Testing Scenarios

### Frontend Testing
These digest files are perfect for testing:
- **UI Rendering:** Verify all categories display correctly
- **Statistics:** Check percentage calculations and urgent highlighting
- **Digest Selector:** Test switching between different digests
- **Responsive Design:** Test with varying amounts of content
- **Empty States:** Use the light load digest to test minimal data
- **Performance:** Use the high volume digest to test with many emails

### Backend Testing
You can use these as reference outputs when testing:
- **Digest Generation:** Compare your generated digests to these examples
- **JSON Serialization:** Verify your output matches this structure
- **Category Distribution:** Check that stats calculations are correct
- **Timestamp Formatting:** Ensure timestamps follow the same format

## File Structure

Each digest JSON file contains:
```json
{
  "timestamp": "ISO 8601 timestamp",
  "total_emails": "integer",
  "urgent_count": "integer",
  "categories": ["array of category names"],
  "emails_by_category": {
    "Category Name": [
      {
        "id": "unique identifier",
        "sender": "email address",
        "sender_name": "display name",
        "subject": "email subject",
        "body": "email body",
        "date": "ISO 8601 timestamp",
        "category": "category name",
        "summary": "AI-generated summary"
      }
    ]
  },
  "stats": [
    {
      "category": "category name",
      "count": "integer",
      "percentage": "float"
    }
  ]
}
```

## Using Example Digests

### View in Frontend
1. Start the frontend: `cd src/frontend && npm run dev`
2. Open `http://localhost:5173`
3. Use the digest selector dropdown to switch between examples
4. Click category cards to expand/collapse email lists

### Generate Your Own
Run the backend script to generate a real digest from your inbox:
```bash
python -m src.backend.main
```

### Clean Up Examples
To remove example digests and start fresh:
```bash
# Keep only .gitkeep
rm digest/digest_*.json
rm digest/digest_*.md
```

## Notes

- All example data is fictional and for testing purposes only
- Email addresses and names are made up
- Timestamps are in the past to distinguish from real digests
- The frontend automatically loads the most recent digest by timestamp
