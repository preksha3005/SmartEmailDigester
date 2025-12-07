# DigestSelector Component Example

## Basic Usage

```tsx
import { DigestSelector } from './components';
import type { DigestMetadata } from './types';

function App() {
  const [digests, setDigests] = useState<DigestMetadata[]>([]);
  const [currentDigestId, setCurrentDigestId] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  // Load available digests on mount
  useEffect(() => {
    async function loadDigests() {
      setIsLoading(true);
      try {
        const availableDigests = await getAllDigests();
        setDigests(availableDigests);
        if (availableDigests.length > 0) {
          setCurrentDigestId(availableDigests[0].id);
        }
      } catch (error) {
        console.error('Failed to load digests:', error);
      } finally {
        setIsLoading(false);
      }
    }
    loadDigests();
  }, []);

  // Handle digest selection
  const handleDigestSelect = async (digestId: string) => {
    setCurrentDigestId(digestId);
    // Load the selected digest
    const digest = digests.find(d => d.id === digestId);
    if (digest) {
      const fullDigest = await loadDigestFile(digest.filename);
      // Update your app state with the loaded digest
    }
  };

  return (
    <div>
      <DigestSelector
        digests={digests}
        currentDigestId={currentDigestId}
        onSelect={handleDigestSelect}
        isLoading={isLoading}
      />
    </div>
  );
}
```

## Props

### `digests: DigestMetadata[]`
Array of available digest metadata objects. Each object should contain:
- `id`: Unique identifier for the digest
- `filename`: Name of the digest file
- `timestamp`: ISO timestamp string
- `email_count`: Number of emails in the digest

### `currentDigestId: string | null`
The ID of the currently selected digest. Pass `null` if no digest is selected.

### `onSelect: (digestId: string) => void`
Callback function called when a user selects a different digest from the dropdown.

### `isLoading?: boolean` (optional)
When `true`, the dropdown is disabled and shows a loading message.

## Features

1. **Dropdown Display**: Shows all available digests in a dropdown menu
2. **Timestamp Formatting**: Displays timestamps in a human-readable format (e.g., "Dec 6, 2024 6:00 PM")
3. **Email Count**: Shows the number of emails in each digest
4. **Current Selection**: Highlights the currently selected digest
5. **Empty State**: Shows a helpful message when no digests are available
6. **Loading State**: Disables interaction and shows loading message during data fetch
7. **Theme Support**: Fully styled for both light and dark modes
8. **Accessibility**: Includes proper ARIA labels and keyboard navigation

## Styling

The component uses Tailwind CSS classes and supports dark mode through the `dark:` prefix. It follows the design system specified in the design document with:
- Rounded corners (8px)
- Smooth transitions (200ms)
- Focus states with blue ring
- Hover effects
- Custom dropdown arrow icon

## Requirements Satisfied

- **13.1**: Lists all available digest files from the digest directory
- **13.2**: Allows user to select a past digest
- **13.3**: Shows generation timestamp for each digest
