# StatsSection Component

## Overview
The StatsSection component displays email statistics and distribution for a digest.

## Requirements Satisfied
- **11.1**: Display total number of emails processed
- **11.2**: Highlight the count of urgent emails  
- **11.3**: Show the percentage distribution across categories
- **11.4**: Use visual indicators (icons, colors)

## Usage

```tsx
import { StatsSection } from './components';
import type { Digest } from './types';

const digest: Digest = {
  timestamp: '2024-12-06T10:30:00Z',
  total_emails: 42,
  urgent_count: 3,
  categories: ['Work', 'Personal', 'Newsletters', 'Urgent'],
  emails_by_category: { /* ... */ },
  stats: [
    { category: 'Work', count: 15, percentage: 35.7 },
    { category: 'Personal', count: 8, percentage: 19.0 },
    { category: 'Newsletters', count: 16, percentage: 38.1 },
    { category: 'Urgent', count: 3, percentage: 7.1 },
  ],
};

function App() {
  return <StatsSection digest={digest} />;
}
```

## Features

### Total Email Count
- Displays the total number of emails in the digest
- Uses a blue email icon for visual indication
- Shown in a light gray background card

### Urgent Email Count
- Prominently highlighted in a red-themed card
- Uses a warning icon to draw attention
- Has a red border to emphasize urgency

### Category Distribution
- Shows each category with its icon and name
- Displays a progress bar indicating the percentage
- Shows both count and percentage for each category
- Progress bars animate smoothly when data changes

### Visual Design
- Responsive grid layout (2 columns on desktop, 1 on mobile)
- Dark mode support with appropriate color adjustments
- Smooth transitions and hover effects
- Accessible with proper ARIA labels

## Props

```typescript
interface StatsSectionProps {
  digest: Digest;
}
```

## Empty State
When there are no statistics (empty digest), the component displays a message: "No email statistics available"
