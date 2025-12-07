/**
 * Unit tests for DigestSelector component
 */

import { describe, it, expect, vi } from 'vitest';
import { DigestSelector } from './DigestSelector';
import type { DigestMetadata } from '../types';

describe('DigestSelector', () => {
  const mockDigests: DigestMetadata[] = [
    {
      id: 'digest_20241206_180004',
      filename: 'digest_20241206_180004.json',
      timestamp: '2024-12-06T18:00:04.989063',
      email_count: 5,
    },
    {
      id: 'digest_20241205_120000',
      filename: 'digest_20241205_120000.json',
      timestamp: '2024-12-05T12:00:00.000000',
      email_count: 10,
    },
    {
      id: 'digest_20241204_090000',
      filename: 'digest_20241204_090000.json',
      timestamp: '2024-12-04T09:00:00.000000',
      email_count: 3,
    },
  ];

  it('should render without crashing with valid props', () => {
    const onSelect = vi.fn();
    expect(() =>
      DigestSelector({
        digests: mockDigests,
        currentDigestId: mockDigests[0].id,
        onSelect,
      })
    ).not.toThrow();
  });

  it('should render without crashing when no digests available', () => {
    const onSelect = vi.fn();
    expect(() =>
      DigestSelector({
        digests: [],
        currentDigestId: null,
        onSelect,
      })
    ).not.toThrow();
  });

  it('should render without crashing when loading', () => {
    const onSelect = vi.fn();
    expect(() =>
      DigestSelector({
        digests: mockDigests,
        currentDigestId: mockDigests[0].id,
        onSelect,
        isLoading: true,
      })
    ).not.toThrow();
  });

  it('should accept valid digest metadata array', () => {
    const onSelect = vi.fn();
    const result = DigestSelector({
      digests: mockDigests,
      currentDigestId: mockDigests[0].id,
      onSelect,
    });
    expect(result).toBeDefined();
  });

  it('should handle null currentDigestId', () => {
    const onSelect = vi.fn();
    const result = DigestSelector({
      digests: mockDigests,
      currentDigestId: null,
      onSelect,
    });
    expect(result).toBeDefined();
  });
});
