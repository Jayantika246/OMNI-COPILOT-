import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { SuggestionChips } from '../components/SuggestionChips';
import { useIntegrationsStore } from '../stores/integrationsStore';

// Mock the integrations store
vi.mock('../stores/integrationsStore');

describe('SuggestionChips Properties', () => {
  it('Property: Always renders suggestion chips', () => {
    const mockOnClick = vi.fn();
    
    (useIntegrationsStore as any).mockReturnValue({
      integrations: [],
    });
    
    render(<SuggestionChips onSuggestionClick={mockOnClick} />);
    
    // Should always show some suggestions
    const chips = screen.getAllByRole('button');
    expect(chips.length).toBeGreaterThan(0);
  });
  
  it('Property: Clicking a chip calls onSuggestionClick with the suggestion text', () => {
    const mockOnClick = vi.fn();
    
    (useIntegrationsStore as any).mockReturnValue({
      integrations: [],
    });
    
    render(<SuggestionChips onSuggestionClick={mockOnClick} />);
    
    const firstChip = screen.getAllByRole('button')[0];
    const chipText = firstChip.textContent;
    
    fireEvent.click(firstChip);
    
    expect(mockOnClick).toHaveBeenCalledWith(chipText);
  });
  
  it('Property: Shows integration-specific suggestions when integrations are connected', () => {
    const mockOnClick = vi.fn();
    
    (useIntegrationsStore as any).mockReturnValue({
      integrations: [
        { name: 'Gmail', status: 'connected' },
        { name: 'Google Drive', status: 'connected' },
      ],
    });
    
    render(<SuggestionChips onSuggestionClick={mockOnClick} />);
    
    const chips = screen.getAllByRole('button');
    const chipTexts = chips.map(chip => chip.textContent);
    
    // Should include Gmail or Drive related suggestions
    const hasRelevantSuggestion = chipTexts.some(text => 
      text?.includes('email') || text?.includes('document') || text?.includes('file')
    );
    
    expect(hasRelevantSuggestion).toBe(true);
  });
  
  it('Property: Shows default suggestions when no integrations are connected', () => {
    const mockOnClick = vi.fn();
    
    (useIntegrationsStore as any).mockReturnValue({
      integrations: [],
    });
    
    render(<SuggestionChips onSuggestionClick={mockOnClick} />);
    
    const chips = screen.getAllByRole('button');
    const chipTexts = chips.map(chip => chip.textContent);
    
    // Should show default/generic suggestions
    expect(chipTexts.length).toBeGreaterThan(0);
  });
  
  it('Property: Limits number of suggestions displayed', () => {
    const mockOnClick = vi.fn();
    
    (useIntegrationsStore as any).mockReturnValue({
      integrations: [
        { name: 'Gmail', status: 'connected' },
        { name: 'Google Drive', status: 'connected' },
        { name: 'Google Calendar', status: 'connected' },
        { name: 'Notion', status: 'connected' },
        { name: 'Slack', status: 'connected' },
      ],
    });
    
    render(<SuggestionChips onSuggestionClick={mockOnClick} />);
    
    const chips = screen.getAllByRole('button');
    
    // Should limit to reasonable number (e.g., 4)
    expect(chips.length).toBeLessThanOrEqual(4);
  });
  
  it('Property: Each chip is clickable', () => {
    const mockOnClick = vi.fn();
    
    (useIntegrationsStore as any).mockReturnValue({
      integrations: [],
    });
    
    render(<SuggestionChips onSuggestionClick={mockOnClick} />);
    
    const chips = screen.getAllByRole('button');
    
    // Click each chip
    chips.forEach(chip => {
      fireEvent.click(chip);
    });
    
    // Should have been called for each chip
    expect(mockOnClick).toHaveBeenCalledTimes(chips.length);
  });
});
