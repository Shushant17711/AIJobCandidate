import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import './App.css';
import { viewTransitionVariants } from './utils/animations';
import { UploadView, ResultsView } from './components';

type ViewType = 'upload' | 'results';

function App() {
  const [currentView, setCurrentView] = useState<ViewType>('upload');
  const [sessionId, setSessionId] = useState<string | null>(null);

  const handleScreeningComplete = (completedSessionId: string) => {
    setSessionId(completedSessionId);
    setCurrentView('results');
  };

  const handleNewScreening = () => {
    // Clear all state
    setSessionId(null);

    // Animate transition back to upload view
    setCurrentView('upload');
  };

  return (
    <div className="min-h-screen bg-gradient-background">
      <div className="container mx-auto px-md sm:px-xl lg:px-2xl py-md sm:py-xl lg:py-2xl">
        <header className="text-center mb-xl sm:mb-2xl lg:mb-3xl">
          <h1 className="text-3xl sm:text-4xl lg:text-5xl font-bold bg-gradient-primary bg-clip-text text-transparent mb-sm sm:mb-md">
            Resume Screening AI
          </h1>
          <p className="text-body sm:text-lg text-neutral-text-secondary px-md">
            Upload job descriptions and resumes to find the best candidates
          </p>
        </header>

        <main>
          <AnimatePresence mode="wait">
            {currentView === 'upload' && (
              <motion.div
                key="upload"
                variants={viewTransitionVariants}
                initial="initial"
                animate="animate"
                exit="exit"
              >
                <UploadView
                  onScreeningComplete={handleScreeningComplete}
                />
              </motion.div>
            )}

            {currentView === 'results' && sessionId && (
              <motion.div
                key="results"
                variants={viewTransitionVariants}
                initial="initial"
                animate="animate"
                exit="exit"
              >
                <ResultsView
                  sessionId={sessionId}
                  onNewScreening={handleNewScreening}
                />
              </motion.div>
            )}
          </AnimatePresence>
        </main>
      </div>
    </div>
  );
}

export default App;
