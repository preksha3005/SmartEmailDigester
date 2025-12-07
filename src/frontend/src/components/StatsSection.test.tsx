/**
 * Basic tests for StatsSection component
 * Validates that the component renders without errors
 */

import { describe, it, expect } from 'vitest';
import { StatsSection } from './StatsSection';
import type { Digest } from '../types';

describe('StatsSection', () => {
  const mockDigest: Digest = {
    timestamp: '2024-12-06T10:30:00Z',
    total_emails: 42,
    urgent_count: 3,
    categories: ['Work', 'Personal', 'Newsletters', 'Urgent'],
    emails_by_category: {
      'Work': [],
      'Personal': [],
      'Newsletters': [],
      'Urgent': [],
    },
    stats: [
      {
        category: 'Work',
        count: 15,
        percentage: 35.7,
      },
      {
        category: 'Personal',
        count: 8,
        percentage: 19.0,
      },
      {
        category: 'Newsletters',
        count: 16,
        percentage: 38.1,
      },
      {
        category: 'Urgent',
        count: 3,
        percentage: 7.1,
      },
    ],
  };

  it('should render without crashing', () => {
    // Basic smoke test - just verify component can be instantiated
    expect(() => StatsSection({ digest: mockDigest })).not.toThrow();
  });

  it('should accept valid digest prop', () => {
    const result = StatsSection({ digest: mockDigest });
    expect(result).toBeDefined();
  });

  it('should handle digest with no stats', () => {
    const emptyDigest: Digest = {
      ...mockDigest,
      total_emails: 0,
      urgent_count: 0,
      stats: [],
    };
    const result = StatsSection({ digest: emptyDigest });
    expect(result).toBeDefined();
  });

  it('should handle digest with zero urgent emails', () => {
    const noUrgentDigest: Digest = {
      ...mockDigest,
      urgent_count: 0,
    };
    const result = StatsSection({ digest: noUrgentDigest });
    expect(result).toBeDefined();
  });
});
