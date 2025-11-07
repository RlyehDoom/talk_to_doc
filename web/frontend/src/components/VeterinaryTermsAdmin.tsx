import { useState, useEffect } from 'react';
import { Plus, Trash2, Save, X } from 'lucide-react';
import { apiClient } from '../services/api';

interface WordCorrection {
  incorrect: string;
  correct: string;
  category: string;
}

interface PhrasePattern {
  name: string;
  pattern: string;
  replacement: string;
  description: string;
}

interface Statistics {
  total_word_corrections: number;
  word_corrections_by_category: Record<string, number>;
  total_phrase_patterns: number;
  total_species_normalizations: number;
  categories: string[];
}

export function VeterinaryTermsAdmin() {
  const [activeTab, setActiveTab] = useState<'words' | 'patterns'>('words');
  const [wordCorrections, setWordCorrections] = useState<Record<string, Record<string, string>>>({});
  const [phrasePatterns, setPhrasePatterns] = useState<Record<string, any>>({});
  const [statistics, setStatistics] = useState<Statistics | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Form states
  const [showAddWordForm, setShowAddWordForm] = useState(false);
  const [showAddPatternForm, setShowAddPatternForm] = useState(false);
  const [newWord, setNewWord] = useState<WordCorrection>({
    incorrect: '',
    correct: '',
    category: 'anatomical_terms',
  });
  const [newPattern, setNewPattern] = useState<PhrasePattern>({
    name: '',
    pattern: '',
    replacement: '',
    description: '',
  });

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      setLoading(true);
      const [words, patterns, stats] = await Promise.all([
        apiClient.getVeterinaryWords(),
        apiClient.getVeterinaryPatterns(),
        apiClient.getVeterinaryStats(),
      ]);
      setWordCorrections(words);
      setPhrasePatterns(patterns);
      setStatistics(stats);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error al cargar datos');
    } finally {
      setLoading(false);
    }
  };

  const handleAddWord = async () => {
    try {
      await apiClient.addVeterinaryWord(newWord);
      setNewWord({ incorrect: '', correct: '', category: 'anatomical_terms' });
      setShowAddWordForm(false);
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error al agregar término');
    }
  };

  const handleDeleteWord = async (category: string, incorrectTerm: string) => {
    if (!confirm(`¿Eliminar el término "${incorrectTerm}"?`)) return;

    try {
      await apiClient.deleteVeterinaryWord(category, incorrectTerm);
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error al eliminar término');
    }
  };

  const handleAddPattern = async () => {
    try {
      await apiClient.addVeterinaryPattern(newPattern);
      setNewPattern({ name: '', pattern: '', replacement: '', description: '' });
      setShowAddPatternForm(false);
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error al agregar patrón');
    }
  };

  const handleDeletePattern = async (patternName: string) => {
    if (!confirm(`¿Eliminar el patrón "${patternName}"?`)) return;

    try {
      await apiClient.deleteVeterinaryPattern(patternName);
      await loadData();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error al eliminar patrón');
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center py-12">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-medical"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <h1 className="text-2xl font-bold text-gray-900 mb-2">
          Administración de Términos Veterinarios
        </h1>
        <p className="text-gray-600">
          Gestiona las correcciones de términos y patrones de frase para mejorar la calidad de las transcripciones
        </p>
      </div>

      {/* Statistics */}
      {statistics && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="bg-white rounded-lg shadow p-4">
            <div className="text-sm text-gray-600">Correcciones de Palabras</div>
            <div className="text-2xl font-bold text-medical">{statistics.total_word_corrections}</div>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <div className="text-sm text-gray-600">Patrones de Frase</div>
            <div className="text-2xl font-bold text-medical">{statistics.total_phrase_patterns}</div>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <div className="text-sm text-gray-600">Normalizaciones de Especie</div>
            <div className="text-2xl font-bold text-medical">{statistics.total_species_normalizations}</div>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <div className="text-sm text-gray-600">Categorías</div>
            <div className="text-2xl font-bold text-medical">{statistics.categories.length}</div>
          </div>
        </div>
      )}

      {/* Error Message */}
      {error && (
        <div className="bg-red-50 border border-red-200 text-red-800 rounded-lg p-4">
          <div className="flex items-center justify-between">
            <span>{error}</span>
            <button onClick={() => setError(null)} className="text-red-600 hover:text-red-800">
              <X className="w-5 h-5" />
            </button>
          </div>
        </div>
      )}

      {/* Tabs */}
      <div className="bg-white rounded-lg shadow-md">
        <div className="border-b border-gray-200">
          <nav className="flex -mb-px">
            <button
              onClick={() => setActiveTab('words')}
              className={`px-6 py-3 border-b-2 font-medium text-sm ${
                activeTab === 'words'
                  ? 'border-medical text-medical'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              Correcciones de Palabras
            </button>
            <button
              onClick={() => setActiveTab('patterns')}
              className={`px-6 py-3 border-b-2 font-medium text-sm ${
                activeTab === 'patterns'
                  ? 'border-medical text-medical'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              Patrones de Frase
            </button>
          </nav>
        </div>

        <div className="p-6">
          {/* Word Corrections Tab */}
          {activeTab === 'words' && (
            <div className="space-y-6">
              <div className="flex justify-between items-center">
                <h2 className="text-lg font-semibold text-gray-900">Correcciones de Palabras</h2>
                <button
                  onClick={() => setShowAddWordForm(!showAddWordForm)}
                  className="flex items-center space-x-2 px-4 py-2 bg-medical text-white rounded-lg hover:bg-medical-dark transition-colors"
                >
                  <Plus className="w-4 h-4" />
                  <span>Agregar Término</span>
                </button>
              </div>

              {/* Add Word Form */}
              {showAddWordForm && (
                <div className="bg-gray-50 rounded-lg p-4 space-y-4">
                  <h3 className="font-medium text-gray-900">Nuevo Término</h3>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Incorrecto
                      </label>
                      <input
                        type="text"
                        value={newWord.incorrect}
                        onChange={(e) => setNewWord({ ...newWord, incorrect: e.target.value })}
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-medical"
                        placeholder="ej: bejiga"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Correcto
                      </label>
                      <input
                        type="text"
                        value={newWord.correct}
                        onChange={(e) => setNewWord({ ...newWord, correct: e.target.value })}
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-medical"
                        placeholder="ej: vejiga"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Categoría
                      </label>
                      <select
                        value={newWord.category}
                        onChange={(e) => setNewWord({ ...newWord, category: e.target.value })}
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-medical"
                      >
                        {statistics?.categories.map((cat) => (
                          <option key={cat} value={cat}>
                            {cat}
                          </option>
                        ))}
                      </select>
                    </div>
                  </div>
                  <div className="flex justify-end space-x-2">
                    <button
                      onClick={() => {
                        setShowAddWordForm(false);
                        setNewWord({ incorrect: '', correct: '', category: 'anatomical_terms' });
                      }}
                      className="px-4 py-2 text-gray-700 bg-gray-200 rounded-lg hover:bg-gray-300 transition-colors"
                    >
                      Cancelar
                    </button>
                    <button
                      onClick={handleAddWord}
                      disabled={!newWord.incorrect || !newWord.correct}
                      className="flex items-center space-x-2 px-4 py-2 bg-medical text-white rounded-lg hover:bg-medical-dark transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      <Save className="w-4 h-4" />
                      <span>Guardar</span>
                    </button>
                  </div>
                </div>
              )}

              {/* Word Corrections List */}
              <div className="space-y-4">
                {Object.entries(wordCorrections).map(([category, corrections]) => {
                  if (category.startsWith('_')) return null;

                  return (
                    <div key={category} className="border border-gray-200 rounded-lg overflow-hidden">
                      <div className="bg-gray-50 px-4 py-3 border-b border-gray-200">
                        <h3 className="font-medium text-gray-900 capitalize">
                          {category.replace(/_/g, ' ')}
                        </h3>
                        <p className="text-sm text-gray-600">
                          {Object.keys(corrections).length} correcciones
                        </p>
                      </div>
                      <div className="divide-y divide-gray-200">
                        {Object.entries(corrections).map(([incorrect, correct]) => (
                          <div key={incorrect} className="px-4 py-3 flex items-center justify-between hover:bg-gray-50">
                            <div className="flex-1 grid grid-cols-2 gap-4">
                              <div>
                                <span className="text-sm text-gray-500">Incorrecto:</span>
                                <span className="ml-2 text-red-600 font-mono">{incorrect}</span>
                              </div>
                              <div>
                                <span className="text-sm text-gray-500">Correcto:</span>
                                <span className="ml-2 text-green-600 font-mono">{correct}</span>
                              </div>
                            </div>
                            <button
                              onClick={() => handleDeleteWord(category, incorrect)}
                              className="ml-4 p-2 text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                              title="Eliminar"
                            >
                              <Trash2 className="w-4 h-4" />
                            </button>
                          </div>
                        ))}
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {/* Phrase Patterns Tab */}
          {activeTab === 'patterns' && (
            <div className="space-y-6">
              <div className="flex justify-between items-center">
                <h2 className="text-lg font-semibold text-gray-900">Patrones de Frase</h2>
                <button
                  onClick={() => setShowAddPatternForm(!showAddPatternForm)}
                  className="flex items-center space-x-2 px-4 py-2 bg-medical text-white rounded-lg hover:bg-medical-dark transition-colors"
                >
                  <Plus className="w-4 h-4" />
                  <span>Agregar Patrón</span>
                </button>
              </div>

              {/* Add Pattern Form */}
              {showAddPatternForm && (
                <div className="bg-gray-50 rounded-lg p-4 space-y-4">
                  <h3 className="font-medium text-gray-900">Nuevo Patrón</h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Nombre
                      </label>
                      <input
                        type="text"
                        value={newPattern.name}
                        onChange={(e) => setNewPattern({ ...newPattern, name: e.target.value })}
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-medical"
                        placeholder="ej: species_canine"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Patrón (regex)
                      </label>
                      <input
                        type="text"
                        value={newPattern.pattern}
                        onChange={(e) => setNewPattern({ ...newPattern, pattern: e.target.value })}
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-medical font-mono text-sm"
                        placeholder="ej: \\bpesi\\s*canin[ao]\\b"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Reemplazo
                      </label>
                      <input
                        type="text"
                        value={newPattern.replacement}
                        onChange={(e) => setNewPattern({ ...newPattern, replacement: e.target.value })}
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-medical"
                        placeholder="ej: especie canina"
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-1">
                        Descripción
                      </label>
                      <input
                        type="text"
                        value={newPattern.description}
                        onChange={(e) => setNewPattern({ ...newPattern, description: e.target.value })}
                        className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-medical"
                        placeholder="Descripción del patrón"
                      />
                    </div>
                  </div>
                  <div className="flex justify-end space-x-2">
                    <button
                      onClick={() => {
                        setShowAddPatternForm(false);
                        setNewPattern({ name: '', pattern: '', replacement: '', description: '' });
                      }}
                      className="px-4 py-2 text-gray-700 bg-gray-200 rounded-lg hover:bg-gray-300 transition-colors"
                    >
                      Cancelar
                    </button>
                    <button
                      onClick={handleAddPattern}
                      disabled={!newPattern.name || !newPattern.pattern || !newPattern.replacement}
                      className="flex items-center space-x-2 px-4 py-2 bg-medical text-white rounded-lg hover:bg-medical-dark transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                      <Save className="w-4 h-4" />
                      <span>Guardar</span>
                    </button>
                  </div>
                </div>
              )}

              {/* Phrase Patterns List */}
              <div className="space-y-3">
                {Object.entries(phrasePatterns).map(([name, pattern]: [string, any]) => {
                  if (name.startsWith('_')) return null;

                  return (
                    <div key={name} className="border border-gray-200 rounded-lg p-4 hover:bg-gray-50">
                      <div className="flex items-start justify-between">
                        <div className="flex-1 space-y-2">
                          <div className="flex items-center space-x-2">
                            <span className="font-medium text-gray-900">{name}</span>
                          </div>
                          <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-sm">
                            <div>
                              <span className="text-gray-500">Patrón:</span>
                              <code className="ml-2 text-blue-600 bg-blue-50 px-2 py-1 rounded">
                                {pattern.pattern}
                              </code>
                            </div>
                            <div>
                              <span className="text-gray-500">Reemplazo:</span>
                              <span className="ml-2 text-green-600 font-medium">
                                {pattern.replacement}
                              </span>
                            </div>
                          </div>
                          {pattern.description && (
                            <p className="text-sm text-gray-600 italic">{pattern.description}</p>
                          )}
                        </div>
                        <button
                          onClick={() => handleDeletePattern(name)}
                          className="ml-4 p-2 text-red-600 hover:bg-red-50 rounded-lg transition-colors"
                          title="Eliminar"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
