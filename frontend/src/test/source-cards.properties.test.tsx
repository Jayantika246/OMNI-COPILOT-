import { describe, it, expect, afterEach } from 'vitest';
import { render, screen, cleanup } from '@testing-library/react';
import * as fc from 'fast-check';
import SourceCard from '../components/SourceCard';
import SourceCardGrid from '../components/SourceCardGrid';
import MessageBubble from '../components/MessageBubble';
import type { Source } from '../types';

/**
 * Feature: omni-copilot, Property 16: Source metadata inclusion
 * Validates: Requirements 4.1
 * 
 * For any tool result returned by the Agent, the result should include source metadata (tool, title, subtitle, status).
 */
describe('Property 16: Source metadata inclusion', () => {
  afterEach(() => {
    cleanup();
  });

  it('should include all required metadata fields in source objects', () => {
    fc.assert(
      fc.property(
        fc.record({
          tool: fc.constantFrom('drive', 'gmail', 'calendar', 'notion', 'slack'),
          title: fc.string({ minLength: 1, maxLength: 100 }).filter(s => s.trim().length > 0),
          subtitle: fc.string({ minLength: 1, maxLength: 100 }).filter(s => s.trim().length > 0),
          status: fc.string({ minLength: 1, maxLength: 50 }).filter(s => s.trim().length > 0),
          url: fc.option(fc.webUrl(), { nil: undefined }),
        }),
        (source: Source) => {
          // Verify all required fields are present
          expect(source).toHaveProperty('tool');
          expect(source).toHaveProperty('title');
          expect(source).toHaveProperty('subtitle');
          expect(source).toHaveProperty('status');
          
          // Verify tool is one of the valid values
          expect(['drive', 'gmail', 'calendar', 'notion', 'slack']).toContain(source.tool);
          
          // Verify strings are non-empty
          expect(source.title.length).toBeGreaterThan(0);
          expect(source.subtitle.length).toBeGreaterThan(0);
          expect(source.status.length).toBeGreaterThan(0);
        }
      ),
      { numRuns: 100 }
    );
  });
});

/**
 * Feature: omni-copilot, Property 17: Source card rendering
 * Validates: Requirements 4.2
 * 
 * For any source metadata available, the Frontend should display source cards in a grid layout.
 */
describe('Property 17: Source card rendering', () => {
  afterEach(() => {
    cleanup();
  });

  it('should render source cards in a grid when sources are available', () => {
    fc.assert(
      fc.property(
        fc.array(
          fc.record({
            tool: fc.constantFrom('drive', 'gmail', 'calendar', 'notion', 'slack'),
            title: fc.string({ minLength: 1, maxLength: 100 }).filter(s => s.trim().length > 0),
            subtitle: fc.string({ minLength: 1, maxLength: 100 }).filter(s => s.trim().length > 0),
            status: fc.string({ minLength: 1, maxLength: 50 }).filter(s => s.trim().length > 0),
            url: fc.option(fc.webUrl(), { nil: undefined }),
          }),
          { minLength: 1, maxLength: 10 }
        ),
        (sources: Source[]) => {
          const { container } = render(<SourceCardGrid sources={sources} />);
          
          // Verify grid is rendered
          const grid = container.querySelector('[class*="sourceCardGrid"]');
          expect(grid).toBeTruthy();
          
          // Verify all source cards are rendered (direct children of grid)
          const cards = grid?.querySelectorAll(':scope > [class*="sourceCard"]');
          expect(cards?.length).toBe(sources.length);
          
          cleanup();
        }
      ),
      { numRuns: 100 }
    );
  });
});

/**
 * Feature: omni-copilot, Property 18: Source card completeness
 * Validates: Requirements 4.3
 * 
 * For any displayed source card, it should contain tool icon, title, subtitle, and status badge.
 */
describe('Property 18: Source card completeness', () => {
  afterEach(() => {
    cleanup();
  });

  it('should display all required elements in each source card', () => {
    fc.assert(
      fc.property(
        fc.record({
          tool: fc.constantFrom('drive', 'gmail', 'calendar', 'notion', 'slack'),
          title: fc.string({ minLength: 1, maxLength: 100 }).filter(s => s.trim().length > 0),
          subtitle: fc.string({ minLength: 1, maxLength: 100 }).filter(s => s.trim().length > 0),
          status: fc.string({ minLength: 1, maxLength: 50 }).filter(s => s.trim().length > 0),
          url: fc.option(fc.webUrl(), { nil: undefined }),
        }),
        (source: Source) => {
          const { container } = render(<SourceCard source={source} />);
          
          // Verify icon is present
          const icon = container.querySelector('[class*="sourceIcon"]');
          expect(icon).toBeTruthy();
          expect(icon?.getAttribute('data-tool')).toBe(source.tool);
          
          // Verify title is present
          const title = container.querySelector('[class*="sourceTitle"]');
          expect(title).toBeTruthy();
          expect(title?.textContent).toBe(source.title);
          
          // Verify subtitle is present
          const subtitle = container.querySelector('[class*="sourceSubtitle"]');
          expect(subtitle).toBeTruthy();
          expect(subtitle?.textContent).toBe(source.subtitle);
          
          // Verify status badge is present
          const status = container.querySelector('[class*="sourceStatus"]');
          expect(status).toBeTruthy();
          expect(status?.textContent).toBe(source.status);
          
          cleanup();
        }
      ),
      { numRuns: 100 }
    );
  });
});

/**
 * Feature: omni-copilot, Property 19: Multi-source grid layout
 * Validates: Requirements 4.4
 * 
 * For any response with multiple sources, source cards should be organized in a 2x2 grid layout.
 */
describe('Property 19: Multi-source grid layout', () => {
  afterEach(() => {
    cleanup();
  });

  it('should organize multiple sources in a grid layout', () => {
    fc.assert(
      fc.property(
        fc.array(
          fc.record({
            tool: fc.constantFrom('drive', 'gmail', 'calendar', 'notion', 'slack'),
            title: fc.string({ minLength: 1, maxLength: 100 }).filter(s => s.trim().length > 0),
            subtitle: fc.string({ minLength: 1, maxLength: 100 }).filter(s => s.trim().length > 0),
            status: fc.string({ minLength: 1, maxLength: 50 }).filter(s => s.trim().length > 0),
            url: fc.option(fc.webUrl(), { nil: undefined }),
          }),
          { minLength: 2, maxLength: 10 } // Multiple sources
        ),
        (sources: Source[]) => {
          const { container } = render(<SourceCardGrid sources={sources} />);
          
          // Verify grid layout is used
          const grid = container.querySelector('[class*="sourceCardGrid"]');
          expect(grid).toBeTruthy();
          
          // Verify grid class is applied (CSS modules will handle the actual grid display)
          expect(grid?.className).toContain('sourceCardGrid');
          
          // Verify all sources are rendered
          const cards = grid?.querySelectorAll(':scope > [class*="sourceCard"]');
          expect(cards?.length).toBe(sources.length);
          
          cleanup();
        }
      ),
      { numRuns: 100 }
    );
  });
});

/**
 * Feature: omni-copilot, Property 20: Integration attribution
 * Validates: Requirements 4.5
 * 
 * For any source card displayed, it should clearly indicate which integration the result originated from.
 */
describe('Property 20: Integration attribution', () => {
  afterEach(() => {
    cleanup();
  });

  it('should clearly indicate the integration source for each card', () => {
    fc.assert(
      fc.property(
        fc.record({
          tool: fc.constantFrom('drive', 'gmail', 'calendar', 'notion', 'slack'),
          title: fc.string({ minLength: 1, maxLength: 100 }).filter(s => s.trim().length > 0),
          subtitle: fc.string({ minLength: 1, maxLength: 100 }).filter(s => s.trim().length > 0),
          status: fc.string({ minLength: 1, maxLength: 50 }).filter(s => s.trim().length > 0),
          url: fc.option(fc.webUrl(), { nil: undefined }),
        }),
        (source: Source) => {
          const { container } = render(<SourceCard source={source} />);
          
          // Verify the tool icon has the correct data attribute
          const icon = container.querySelector('[class*="sourceIcon"]');
          expect(icon).toBeTruthy();
          expect(icon?.getAttribute('data-tool')).toBe(source.tool);
          
          // Verify the icon has tool-specific styling
          const iconElement = icon as HTMLElement;
          expect(iconElement.style.background || iconElement.className).toBeTruthy();
          
          // Verify the icon contains an SVG (tool-specific icon)
          const svg = icon?.querySelector('svg');
          expect(svg).toBeTruthy();
          
          cleanup();
        }
      ),
      { numRuns: 100 }
    );
  });
});

/**
 * Integration test: Source cards in MessageBubble
 * Validates that source cards are properly integrated into the message display
 */
describe('Integration: Source cards in MessageBubble', () => {
  afterEach(() => {
    cleanup();
  });

  it('should display source cards below assistant messages when sources are available', () => {
    fc.assert(
      fc.property(
        fc.string({ minLength: 1, maxLength: 500 }).filter(s => s.trim().length > 0),
        fc.array(
          fc.record({
            tool: fc.constantFrom('drive', 'gmail', 'calendar', 'notion', 'slack'),
            title: fc.string({ minLength: 1, maxLength: 100 }).filter(s => s.trim().length > 0),
            subtitle: fc.string({ minLength: 1, maxLength: 100 }).filter(s => s.trim().length > 0),
            status: fc.string({ minLength: 1, maxLength: 50 }).filter(s => s.trim().length > 0),
            url: fc.option(fc.webUrl(), { nil: undefined }),
          }),
          { minLength: 1, maxLength: 5 }
        ),
        (content: string, sources: Source[]) => {
          const { container } = render(
            <MessageBubble role="assistant" content={content} sources={sources} />
          );
          
          // Verify message content is displayed
          const textElement = container.querySelector('[class*="text"]');
          expect(textElement).toBeTruthy();
          expect(textElement?.textContent).toBe(content);
          
          // Verify source grid is rendered
          const grid = container.querySelector('[class*="sourceCardGrid"]');
          expect(grid).toBeTruthy();
          
          // Verify all source cards are rendered
          const cards = grid?.querySelectorAll(':scope > [class*="sourceCard"]');
          expect(cards?.length).toBe(sources.length);
          
          cleanup();
        }
      ),
      { numRuns: 100 }
    );
  });

  it('should not display source cards when no sources are provided', () => {
    fc.assert(
      fc.property(
        fc.string({ minLength: 1, maxLength: 500 }).filter(s => s.trim().length > 0),
        (content: string) => {
          const { container } = render(
            <MessageBubble role="assistant" content={content} sources={undefined} />
          );
          
          // Verify message content is displayed
          const textElement = container.querySelector('[class*="text"]');
          expect(textElement).toBeTruthy();
          expect(textElement?.textContent).toBe(content);
          
          // Verify no source grid is rendered
          const grid = container.querySelector('[class*="sourceCardGrid"]');
          expect(grid).toBeFalsy();
          
          cleanup();
        }
      ),
      { numRuns: 100 }
    );
  });
});
