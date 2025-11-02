# Frontend Testing Guide

This document describes the testing setup and how to run tests for the Resume Screening Web UI.

## Test Structure

The project includes three types of tests:

### 1. Unit Tests
Located in `src/components/__tests__/`

Tests individual components in isolation:
- **FileDropZone.test.tsx** - Tests file drop zone validation and events
- **UploadView.test.tsx** - Tests upload view state management
- **ProcessingView.test.tsx** - Tests processing view polling logic
- **ResultsView.test.tsx** - Tests results view rendering and interactions

### 2. Integration Tests
Located in `src/__tests__/integration/`

Tests component interactions and API communication:
- **fileUploadFlow.test.tsx** - Tests complete file upload workflow
- **apiCommunication.test.tsx** - Tests API integration
- **errorHandling.test.tsx** - Tests error handling across components

### 3. E2E Tests
Located in `cypress/e2e/`

Tests complete user workflows:
- **screening-workflow.cy.ts** - Tests end-to-end screening workflow, responsive design, and error scenarios

## Running Tests

### Unit and Integration Tests (Vitest)

```bash
# Run all tests once
npm test

# Run tests in watch mode
npm run test:watch

# Run tests with UI
npm run test:ui

# Run tests with coverage
npm run test:coverage
```

### E2E Tests (Cypress)

```bash
# Open Cypress Test Runner (interactive)
npm run cypress

# Run Cypress tests headlessly
npm run cypress:headless

# Run E2E tests with dev server (recommended)
npm run test:e2e
```

**Note:** For E2E tests, ensure the backend API is running on `http://localhost:5000` or mock the API responses.

## Test Configuration

### Vitest Configuration
- Configuration: `vite.config.ts`
- Setup file: `src/test/setup.ts`
- Test utilities: `src/test/utils.tsx`

### Cypress Configuration
- Configuration: `cypress.config.ts`
- Support files: `cypress/support/`
- Custom commands: `cypress/support/commands.ts`

## Writing Tests

### Unit Test Example

```typescript
import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '../../test/utils';
import MyComponent from '../MyComponent';

describe('MyComponent', () => {
  it('renders correctly', () => {
    render(<MyComponent />);
    expect(screen.getByText('Hello')).toBeInTheDocument();
  });
});
```

### Integration Test Example

```typescript
import { describe, it, expect, vi } from 'vitest';
import { render, screen, waitFor } from '../../test/utils';
import userEvent from '@testing-library/user-event';

describe('Feature Integration', () => {
  it('completes workflow', async () => {
    const user = userEvent.setup();
    render(<MyComponent />);
    
    await user.click(screen.getByRole('button'));
    await waitFor(() => {
      expect(screen.getByText('Success')).toBeInTheDocument();
    });
  });
});
```

### E2E Test Example

```typescript
describe('User Workflow', () => {
  it('completes task', () => {
    cy.visit('/');
    cy.contains('Start').click();
    cy.contains('Complete').should('be.visible');
  });
});
```

## Test Coverage

Current test coverage focuses on:
- Core component functionality
- User interactions and state management
- API communication and error handling
- Responsive design behavior
- Complete user workflows

## Continuous Integration

Tests can be integrated into CI/CD pipelines:

```yaml
# Example GitHub Actions workflow
- name: Run Tests
  run: |
    npm test
    npm run cypress:headless
```

## Troubleshooting

### Tests Timing Out
- Increase timeout in test: `{ timeout: 10000 }`
- Check for unresolved promises
- Verify mock implementations

### Cypress Tests Failing
- Ensure dev server is running
- Check baseUrl in `cypress.config.ts`
- Verify API endpoints are accessible

### Mock Issues
- Clear mocks between tests: `vi.clearAllMocks()`
- Verify mock implementations match actual API

## Best Practices

1. **Test Behavior, Not Implementation** - Focus on what users see and do
2. **Use Semantic Queries** - Prefer `getByRole`, `getByLabelText` over `getByTestId`
3. **Avoid Testing Implementation Details** - Don't test internal state or methods
4. **Keep Tests Independent** - Each test should run in isolation
5. **Use Meaningful Assertions** - Make test failures easy to understand
6. **Mock External Dependencies** - Mock API calls, timers, etc.
7. **Test Error States** - Don't just test the happy path

## Resources

- [Vitest Documentation](https://vitest.dev/)
- [Testing Library](https://testing-library.com/)
- [Cypress Documentation](https://docs.cypress.io/)
