# Resume Screening AI - Frontend

A modern React-based web interface for the Resume Screening AI system.

## Tech Stack

- **React 18+** - UI framework
- **TypeScript** - Type safety
- **Vite** - Build tool and dev server
- **Tailwind CSS** - Utility-first styling
- **Framer Motion** - Animations
- **Axios** - HTTP client
- **React Dropzone** - File upload

## Project Structure

```
src/
├── components/     # React components
├── hooks/          # Custom React hooks
├── services/       # API client and services
│   └── api.ts      # Axios-based API client
├── types/          # TypeScript type definitions
│   └── index.ts    # Shared interfaces
├── App.tsx         # Main application component
├── main.tsx        # Application entry point
└── index.css       # Global styles with Tailwind
```

## Getting Started

### Prerequisites

- Node.js 18+ and npm

### Installation

```bash
# Install dependencies
npm install
```

### Development

```bash
# Start development server
npm run dev
```

The application will be available at `http://localhost:5173/`

### Build

```bash
# Build for production
npm run build
```

### Preview Production Build

```bash
# Preview production build locally
npm run preview
```

## Environment Variables

Create a `.env` file in the frontend directory:

```
VITE_API_BASE_URL=http://localhost:5000
```

## API Client

The API client is located at `src/services/api.ts` and provides methods for:

- `uploadFiles(jobDescription, resumes)` - Upload files for screening
- `startScreening(sessionId)` - Start the screening process
- `getStatus(sessionId)` - Get processing status
- `getResults(sessionId)` - Retrieve screening results
- `exportCSV(sessionId)` - Download results as CSV
- `pollStatus(sessionId, onProgress)` - Poll status with callback

## TypeScript Types

All TypeScript interfaces are defined in `src/types/index.ts`:

- `UploadedFile` - File upload representation
- `ScreeningSession` - Session state
- `RankedCandidate` - Candidate result data
- `ScreeningResults` - Complete results
- API response types

## Next Steps

The following components will be implemented in subsequent tasks:

1. File upload components (FileDropZone, FileList, UploadView)
2. Processing view with progress tracking
3. Results dashboard with candidate cards
4. Animations and visual effects
5. Responsive design
6. Error handling

## Development Notes

- The project uses Tailwind CSS v4 with CSS variables for theming
- All API calls go through the centralized API client
- TypeScript strict mode is enabled for type safety
- Components will be added incrementally following the implementation plan
