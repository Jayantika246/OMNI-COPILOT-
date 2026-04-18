import { describe, it, expect, beforeEach, vi, afterEach } from 'vitest';
import { render, screen, waitFor, act, cleanup } from '@testing-library/react';
import * as fc from 'fast-check';
import IntegrationsPanelSidebar from '../components/IntegrationsPanelSidebar';
import { useIntegrationsStore } from '../stores/integrationsStore';
import { Integration } from '../types';

/**
 * Feature: omni-copilot, Property 50: Integration list rendering
 * Validates: Requirements 12.2
 * 
 * For any list of fetched integrations, the Frontend should display each integration in the sidebar panel.
 */
describe('Property 50: Integration list rendering', () => {
  beforeEach(() => {
    // Reset the store before each test
    useIntegrationsStore.setState({ integrations: [], fetchIntegrations: vi.fn() });
  });

  afterEach(() => {
    cleanup();
  });

  it('should render all integrations in the list', () => {
    fc.assert(
      fc.property(
        fc.array(
          fc.record({
            id: fc.integer({ min: 1, max: 10000 }),
            provider: fc.constantFrom('drive', 'gmail', 'calendar', 'notion', 'slack'),
            connected: fc.boolean(),
            scope: fc.string(),
          }),
          { minLength: 0, maxLength: 10 }
        ),
        (integrations: Integration[]) => {
          // Set the integrations in the store with a mock fetch function
          useIntegrationsStore.setState({ 
            integrations,
            fetchIntegrations: vi.fn()
          });

          // Render the component wrapped in act
          let container: HTMLElement;
          act(() => {
            const result = render(<IntegrationsPanelSidebar />);
            container = result.container;
          });

          // Verify each integration is rendered
          const providerNames: Record<string, string> = {
            drive: 'Google Drive',
            gmail: 'Gmail',
            calendar: 'Google Calendar',
            notion: 'Notion',
            slack: 'Slack',
          };

          integrations.forEach((integration) => {
            const expectedName = providerNames[integration.provider];
            const elements = screen.queryAllByText(expectedName);
            expect(elements.length).toBeGreaterThan(0);
          });

          // Verify the count matches
          const integrationItems = container!.querySelectorAll('[class*="integrationItem"]');
          expect(integrationItems.length).toBe(integrations.length);

          // Cleanup after each property test iteration
          cleanup();
        }
      ),
      { numRuns: 100 }
    );
  });
});

/**
 * Feature: omni-copilot, Property 51: Connected integration indicator
 * Validates: Requirements 12.3
 * 
 * For any connected integration, the system should display a green status indicator.
 */
describe('Property 51: Connected integration indicator', () => {
  beforeEach(() => {
    useIntegrationsStore.setState({ integrations: [], fetchIntegrations: vi.fn() });
  });

  afterEach(() => {
    cleanup();
  });

  it('should display green indicator for connected integrations', () => {
    fc.assert(
      fc.property(
        fc.array(
          fc.record({
            id: fc.integer({ min: 1, max: 10000 }),
            provider: fc.constantFrom('drive', 'gmail', 'calendar', 'notion', 'slack'),
            connected: fc.constant(true), // Only connected integrations
            scope: fc.string(),
          }),
          { minLength: 1, maxLength: 5 }
        ),
        (integrations: Integration[]) => {
          useIntegrationsStore.setState({ 
            integrations,
            fetchIntegrations: vi.fn()
          });

          let container: HTMLElement;
          act(() => {
            const result = render(<IntegrationsPanelSidebar />);
            container = result.container;
          });

          // Find all status dots
          const statusDots = container!.querySelectorAll('[class*="statusDot"]');
          
          // All should have the connected class
          statusDots.forEach((dot) => {
            expect(dot.className).toContain('connected');
          });

          expect(statusDots.length).toBe(integrations.length);

          // Cleanup after each property test iteration
          cleanup();
        }
      ),
      { numRuns: 100 }
    );
  });
});

/**
 * Feature: omni-copilot, Property 52: Disconnected integration indicator
 * Validates: Requirements 12.4
 * 
 * For any disconnected integration, the system should display a grey status indicator.
 */
describe('Property 52: Disconnected integration indicator', () => {
  beforeEach(() => {
    useIntegrationsStore.setState({ integrations: [], fetchIntegrations: vi.fn() });
  });

  afterEach(() => {
    cleanup();
  });

  it('should display grey indicator for disconnected integrations', () => {
    fc.assert(
      fc.property(
        fc.array(
          fc.record({
            id: fc.integer({ min: 1, max: 10000 }),
            provider: fc.constantFrom('drive', 'gmail', 'calendar', 'notion', 'slack'),
            connected: fc.constant(false), // Only disconnected integrations
            scope: fc.string(),
          }),
          { minLength: 1, maxLength: 5 }
        ),
        (integrations: Integration[]) => {
          useIntegrationsStore.setState({ 
            integrations,
            fetchIntegrations: vi.fn()
          });

          let container: HTMLElement;
          act(() => {
            const result = render(<IntegrationsPanelSidebar />);
            container = result.container;
          });

          // Find all status dots
          const statusDots = container!.querySelectorAll('[class*="statusDot"]');
          
          // All should have the disconnected class
          statusDots.forEach((dot) => {
            expect(dot.className).toContain('disconnected');
          });

          expect(statusDots.length).toBe(integrations.length);

          // Cleanup after each property test iteration
          cleanup();
        }
      ),
      { numRuns: 100 }
    );
  });
});

/**
 * Feature: omni-copilot, Property 53: Real-time status updates
 * Validates: Requirements 12.5
 * 
 * For any integration status change, the Frontend should update the status indicator in real-time.
 */
describe('Property 53: Real-time status updates', () => {
  beforeEach(() => {
    useIntegrationsStore.setState({ integrations: [], fetchIntegrations: vi.fn() });
  });

  afterEach(() => {
    cleanup();
  });

  it('should update status indicator when integration status changes', async () => {
    fc.assert(
      fc.asyncProperty(
        fc.record({
          id: fc.integer({ min: 1, max: 10000 }),
          provider: fc.constantFrom('drive', 'gmail', 'calendar', 'notion', 'slack'),
          connected: fc.boolean(),
          scope: fc.string(),
        }),
        async (integration: Integration) => {
          // Set initial integration
          useIntegrationsStore.setState({ 
            integrations: [integration],
            fetchIntegrations: vi.fn()
          });

          let container: HTMLElement;
          let rerender: (ui: React.ReactElement) => void;
          
          act(() => {
            const result = render(<IntegrationsPanelSidebar />);
            container = result.container;
            rerender = result.rerender;
          });

          // Verify initial status
          const initialDot = container!.querySelector('[class*="statusDot"]');
          expect(initialDot).toBeTruthy();
          const initialClass = integration.connected ? 'connected' : 'disconnected';
          expect(initialDot?.className).toContain(initialClass);

          // Toggle the connection status
          const updatedIntegration = { ...integration, connected: !integration.connected };
          
          act(() => {
            useIntegrationsStore.setState({ 
              integrations: [updatedIntegration],
              fetchIntegrations: vi.fn()
            });
            // Re-render to trigger update
            rerender!(<IntegrationsPanelSidebar />);
          });

          // Wait for the update
          await waitFor(() => {
            const updatedDot = container!.querySelector('[class*="statusDot"]');
            const expectedClass = updatedIntegration.connected ? 'connected' : 'disconnected';
            expect(updatedDot?.className).toContain(expectedClass);
          });

          // Cleanup after each property test iteration
          cleanup();
        }
      ),
      { numRuns: 100 }
    );
  });
});
