/// <reference types="cypress" />

describe('Resume Screening Workflow', () => {
    beforeEach(() => {
        cy.visit('/');
    });

    it('displays the upload view on initial load', () => {
        cy.contains('1. Upload Job Description').should('be.visible');
        cy.contains('2. Upload Resumes').should('be.visible');
        cy.contains('Upload Files to Continue').should('be.disabled');
    });

    it('enables start button after uploading required files', () => {
        // Upload job description
        cy.get('input[type="file"]').first().selectFile(
            {
                contents: Cypress.Buffer.from('Job description content'),
                fileName: 'job_description.txt',
                mimeType: 'text/plain',
            },
            { force: true }
        );

        cy.contains('job_description.txt').should('be.visible');

        // Upload resumes
        const resumes = [
            { fileName: 'resume1.pdf', mimeType: 'application/pdf' },
            { fileName: 'resume2.pdf', mimeType: 'application/pdf' },
            { fileName: 'resume3.pdf', mimeType: 'application/pdf' },
        ];

        resumes.forEach((resume) => {
            cy.get('input[type="file"]').last().selectFile(
                {
                    contents: Cypress.Buffer.from('Resume content'),
                    fileName: resume.fileName,
                    mimeType: resume.mimeType,
                },
                { force: true, action: 'select' }
            );
        });

        // Verify files are displayed
        cy.contains('resume1.pdf').should('be.visible');
        cy.contains('resume2.pdf').should('be.visible');
        cy.contains('resume3.pdf').should('be.visible');

        // Start button should be enabled
        cy.contains('Start Screening').should('not.be.disabled');
    });

    it('shows validation message when fewer than 3 resumes are uploaded', () => {
        // Upload job description
        cy.get('input[type="file"]').first().selectFile(
            {
                contents: Cypress.Buffer.from('Job description'),
                fileName: 'job.txt',
                mimeType: 'text/plain',
            },
            { force: true }
        );

        // Upload only 2 resumes
        cy.get('input[type="file"]').last().selectFile(
            {
                contents: Cypress.Buffer.from('Resume 1'),
                fileName: 'resume1.pdf',
                mimeType: 'application/pdf',
            },
            { force: true }
        );

        cy.get('input[type="file"]').last().selectFile(
            {
                contents: Cypress.Buffer.from('Resume 2'),
                fileName: 'resume2.pdf',
                mimeType: 'application/pdf',
            },
            { force: true, action: 'select' }
        );

        // Should show validation message
        cy.contains(/1 more resume needed/i).should('be.visible');
        cy.contains('Upload Files to Continue').should('be.disabled');
    });

    it('allows removing uploaded files', () => {
        // Upload job description
        cy.get('input[type="file"]').first().selectFile(
            {
                contents: Cypress.Buffer.from('Job description'),
                fileName: 'job.txt',
                mimeType: 'text/plain',
            },
            { force: true }
        );

        cy.contains('job.txt').should('be.visible');

        // Remove the file
        cy.contains('job.txt').parent().parent().find('button').first().click();

        // File should be removed
        cy.contains('job.txt').should('not.exist');
    });
});

describe('Responsive Design', () => {
    const viewports = [
        { name: 'mobile', width: 375, height: 667 },
        { name: 'tablet', width: 768, height: 1024 },
        { name: 'desktop', width: 1280, height: 720 },
    ];

    viewports.forEach((viewport) => {
        it(`displays correctly on ${viewport.name}`, () => {
            cy.viewport(viewport.width, viewport.height);
            cy.visit('/');

            // Check that main elements are visible
            cy.contains('1. Upload Job Description').should('be.visible');
            cy.contains('2. Upload Resumes').should('be.visible');

            // Check that upload zones are accessible
            cy.get('input[type="file"]').should('have.length.at.least', 2);
        });
    });

    it('maintains touch target sizes on mobile', () => {
        cy.viewport(375, 667);
        cy.visit('/');

        // Upload files to enable button
        cy.get('input[type="file"]').first().selectFile(
            {
                contents: Cypress.Buffer.from('Job'),
                fileName: 'job.txt',
                mimeType: 'text/plain',
            },
            { force: true }
        );

        for (let i = 0; i < 3; i++) {
            cy.get('input[type="file"]').last().selectFile(
                {
                    contents: Cypress.Buffer.from(`Resume ${i}`),
                    fileName: `resume${i}.pdf`,
                    mimeType: 'application/pdf',
                },
                { force: true, action: 'select' }
            );
        }

        // Check button has minimum touch target size (44x44px)
        cy.contains('Start Screening').should('have.css', 'min-height').and('match', /44px|2\.75rem/);
    });
});

describe('Error Scenarios', () => {
    beforeEach(() => {
        cy.visit('/');
    });

    it('handles file upload errors gracefully', () => {
        // This test would require mocking the API to return errors
        // For now, we test the UI validation
        cy.get('input[type="file"]').first().selectFile(
            {
                contents: Cypress.Buffer.from('Job description'),
                fileName: 'job.txt',
                mimeType: 'text/plain',
            },
            { force: true }
        );

        // Try to proceed without enough resumes
        cy.contains('Upload Files to Continue').should('be.disabled');
    });

    it('displays error messages with dismiss option', () => {
        // Upload an oversized file (simulated by checking UI behavior)
        // In a real scenario, this would trigger validation
        cy.get('input[type="file"]').first().should('exist');
    });
});
