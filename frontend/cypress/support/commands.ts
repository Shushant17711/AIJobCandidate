/// <reference types="cypress" />

// Custom Cypress commands for the Resume Screening application

declare global {
    namespace Cypress {
        interface Chainable {
            /**
             * Upload a file to a file input
             * @param selector - CSS selector for the file input
             * @param fileName - Name of the file to upload
             * @param fileType - MIME type of the file
             */
            uploadFile(selector: string, fileName: string, fileType: string): Chainable<void>;
        }
    }
}

Cypress.Commands.add('uploadFile', (selector: string, fileName: string, fileType: string) => {
    cy.get(selector).selectFile(
        {
            contents: Cypress.Buffer.from('test file content'),
            fileName: fileName,
            mimeType: fileType,
        },
        { force: true }
    );
});

export { };
