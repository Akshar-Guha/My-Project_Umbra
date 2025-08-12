import React, { useState } from 'react';
import { generateLLMContent, LLMQuery, LLMResponse } from '../services/api';

const LLMContentGenerator: React.FC = () => {
  const [userQuestion, setUserQuestion] = useState('');
  const [context, setContext] = useState('');
  const [maxTokens, setMaxTokens] = useState(500);
  const [temperature, setTemperature] = useState(0.7);
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState<LLMResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleGenerateContent = async () => {
    if (!userQuestion.trim()) {
      setError('Please enter a question or prompt');
      return;
    }

    setLoading(true);
    setError(null);
    setResponse(null);

    try {
      const query: LLMQuery = {
        user_question: userQuestion,
        context: context || undefined,
        max_tokens: maxTokens,
        temperature: temperature
      };

      const result = await generateLLMContent(query);
      setResponse(result);
    } catch (err) {
      setError('Failed to generate content');
      console.error('LLM generation error:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto p-6 bg-white rounded-lg shadow-lg">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">AI Content Generator</h2>
      
      {/* Input Form */}
      <div className="space-y-4 mb-6">
        <div>
          <label htmlFor="userQuestion" className="block text-sm font-medium text-gray-700 mb-2">
            Question or Prompt
          </label>
          <textarea
            id="userQuestion"
            value={userQuestion}
            onChange={(e) => setUserQuestion(e.target.value)}
            placeholder="Enter your question or prompt for the AI to respond to..."
            className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
            rows={3}
          />
        </div>

        <div>
          <label htmlFor="context" className="block text-sm font-medium text-gray-700 mb-2">
            Context (Optional)
          </label>
          <textarea
            id="context"
            value={context}
            onChange={(e) => setContext(e.target.value)}
            placeholder="Provide additional context to help the AI understand your question better..."
            className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
            rows={3}
          />
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label htmlFor="maxTokens" className="block text-sm font-medium text-gray-700 mb-2">
              Max Tokens: {maxTokens}
            </label>
            <input
              type="range"
              id="maxTokens"
              min="100"
              max="2000"
              step="50"
              value={maxTokens}
              onChange={(e) => setMaxTokens(parseInt(e.target.value))}
              className="w-full"
            />
            <div className="flex justify-between text-xs text-gray-500 mt-1">
              <span>100</span>
              <span>2000</span>
            </div>
          </div>

          <div>
            <label htmlFor="temperature" className="block text-sm font-medium text-gray-700 mb-2">
              Temperature: {temperature}
            </label>
            <input
              type="range"
              id="temperature"
              min="0"
              max="1"
              step="0.1"
              value={temperature}
              onChange={(e) => setTemperature(parseFloat(e.target.value))}
              className="w-full"
            />
            <div className="flex justify-between text-xs text-gray-500 mt-1">
              <span>0 (Focused)</span>
              <span>1 (Creative)</span>
            </div>
          </div>
        </div>

        <button
          onClick={handleGenerateContent}
          disabled={loading || !userQuestion.trim()}
          className="w-full px-4 py-2 font-medium text-white bg-indigo-600 rounded-md hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:bg-gray-400"
        >
          {loading ? 'Generating Content...' : 'Generate Content'}
        </button>
      </div>

      {/* Error Display */}
      {error && (
        <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-md">
          <p className="text-red-600">{error}</p>
        </div>
      )}

      {/* Response Display */}
      {response && (
        <div className="space-y-4">
          <div className="bg-gray-50 p-4 rounded-md">
            <h3 className="text-lg font-semibold text-gray-900 mb-2">AI Response</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm text-gray-600 mb-4">
              <div>
                <span className="font-medium">Model:</span> {response.model_id}
              </div>
              {response.usage && (
                <>
                  <div>
                    <span className="font-medium">Tokens Used:</span> {response.usage.total_tokens}
                  </div>
                  <div>
                    <span className="font-medium">Completion:</span> {response.usage.completion_tokens}
                  </div>
                </>
              )}
            </div>
          </div>

          <div className="border border-gray-200 rounded-md p-4">
            <div className="prose max-w-none">
              <div className="whitespace-pre-wrap text-gray-800">
                {response.content}
              </div>
            </div>
          </div>

          {response.usage && (
            <div className="text-xs text-gray-500 text-center">
              Prompt tokens: {response.usage.prompt_tokens} | 
              Completion tokens: {response.usage.completion_tokens} | 
              Total tokens: {response.usage.total_tokens}
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default LLMContentGenerator;
