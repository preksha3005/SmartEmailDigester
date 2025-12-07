/**
 * Basic tests for EmailItem component
 * Validates that the component renders without errors
 */

import { describe, it, expect } from 'vitest';
import { EmailItem } from './EmailItem';
import type { ProcessedEmail } from '../types';

describe('EmailItem', () => {
  const mockEmail: ProcessedEmail = {
    id: '1',
    sender: 'test@example.com',
    sender_name: 'Test User',
    subject: 'Test Subject',
    body: 'Test body content',
    date: '2024-12-06T09:15:00Z',
    category: 'Work',
    summary: 'This is a test email summary',
  };

  it('should render without crashing', () => {
    // Basic smoke test - just verify component can be instantiated
    expect(() => EmailItem({ email: mockEmail })).not.toThrow();
  });

  it('should accept valid email prop', () => {
    const result = EmailItem({ email: mockEmail });
    expect(result).toBeDefined();
  });
});
