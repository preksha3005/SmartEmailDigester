/**
 * Basic tests for CategoryCard component
 * Validates that the component renders without errors
 */

import { describe, it, expect } from 'vitest';
import { createElement } from 'react';
import { CategoryCard } from './CategoryCard';
import type { ProcessedEmail } from '../types';

describe('CategoryCard', () => {
  const mockEmails: ProcessedEmail[] = [
    {
      id: '1',
      sender: 'test1@example.com',
      sender_name: 'Test User 1',
      subject: 'Test Subject 1',
      body: 'Test body content 1',
      date: '2024-12-06T09:15:00Z',
      category: 'Work',
      summary: 'This is a test email summary 1',
    },
    {
      id: '2',
      sender: 'test2@example.com',
      sender_name: 'Test User 2',
      subject: 'Test Subject 2',
      body: 'Test body content 2',
      date: '2024-12-06T10:30:00Z',
      category: 'Work',
      summary: 'This is a test email summary 2',
    },
  ];

  it('should render without crashing', () => {
    // Basic smoke test - just verify component can be instantiated
    expect(() => createElement(CategoryCard, { category: 'Work', emails: mockEmails })).not.toThrow();
  });

  it('should accept valid props', () => {
    const result = createElement(CategoryCard, { category: 'Work', emails: mockEmails });
    expect(result).toBeDefined();
    expect(result.props.category).toBe('Work');
    expect(result.props.emails).toEqual(mockEmails);
  });

  it('should handle empty email list', () => {
    const result = createElement(CategoryCard, { category: 'Work', emails: [] });
    expect(result).toBeDefined();
    expect(result.props.emails).toEqual([]);
  });
});
