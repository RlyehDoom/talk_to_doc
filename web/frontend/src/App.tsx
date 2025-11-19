import { BrowserRouter as Router, Routes, Route, Link, useLocation, useNavigate } from 'react-router-dom';
import { FileAudio, Home as HomeIcon, Settings } from 'lucide-react';
import { Home } from './components/Home';
import { VeterinaryTermsAdmin } from './components/VeterinaryTermsAdmin';


function Navigation() {
  const location = useLocation();
  const navigate = useNavigate();

  const isActive = (path: string) => {
    return location.pathname === path;
  };

  const handleHomeClick = (e: React.MouseEvent) => {
    e.preventDefault();
    // Use timestamp to ensure state always changes
    navigate('/', { state: { reset: true, timestamp: Date.now() }, replace: true });
  };

  return (
    <nav className="flex flex-wrap gap-2 sm:space-x-1">
      <Link
        to="/"
        onClick={handleHomeClick}
        className={`flex items-center space-x-1.5 sm:space-x-2 px-3 sm:px-4 py-1.5 sm:py-2 rounded-lg transition-colors text-sm sm:text-base ${
          isActive('/')
            ? 'bg-medical text-white'
            : 'text-gray-700 hover:bg-gray-100'
        }`}
      >
        <HomeIcon className="w-4 h-4 flex-shrink-0" />
        <span className="whitespace-nowrap">Inicio</span>
      </Link>
      <Link
        to="/admin"
        className={`flex items-center space-x-1.5 sm:space-x-2 px-3 sm:px-4 py-1.5 sm:py-2 rounded-lg transition-colors text-sm sm:text-base ${
          isActive('/admin')
            ? 'bg-medical text-white'
            : 'text-gray-700 hover:bg-gray-100'
        }`}
      >
        <Settings className="w-4 h-4 flex-shrink-0" />
        <span className="whitespace-nowrap">Administrar Términos</span>
      </Link>
    </nav>
  );
}

function App() {

  return (
    <Router basename="/talk-to-doc">
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-indigo-50">
        {/* Header */}
        <header className="bg-white shadow-sm border-b border-gray-200">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 sm:py-6">
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
              <div className="flex items-center space-x-2 sm:space-x-3">
                <div className="p-1.5 sm:p-2 bg-medical rounded-lg flex-shrink-0">
                  <FileAudio className="w-6 h-6 sm:w-8 sm:h-8 text-white" />
                </div>
                <div className="min-w-0">
                  <h1 className="text-xl sm:text-2xl lg:text-3xl font-bold text-gray-900 truncate">
                    Talk to Doc
                  </h1>
                  <p className="text-xs sm:text-sm text-gray-600 mt-0.5 sm:mt-1 line-clamp-1">
                    Transcripción y Generación de Informes Médicos
                  </p>
                </div>
              </div>
              <Navigation />
            </div>
          </div>
        </header>

        {/* Main Content */}
        <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 sm:py-6 lg:py-8">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/admin" element={<VeterinaryTermsAdmin />} />
          </Routes>
        </main>

        {/* Footer */}
        <footer className="bg-white border-t border-gray-200 mt-8 sm:mt-12">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 sm:py-6">
            <div className="text-center text-xs sm:text-sm text-gray-600">
              <p className="leading-relaxed">
                Talk to Doc AI v1.0.0 - POC - Transcripción Médica Veterinaria
              </p>
              <p className="mt-1 leading-relaxed">
                Desarrollado con custom AI model, FastAPI, React y TypeScript
              </p>
              <p className="mt-2 text-gray-500">
                Por <a href="https://joseluisyr.com" target="_blank" rel="noopener noreferrer" className="text-medical hover:text-medical-dark hover:underline font-medium">José Luis Yañez Rojas</a>
              </p>
            </div>
          </div>
        </footer>
      </div>
    </Router>
  );
}

export default App;
