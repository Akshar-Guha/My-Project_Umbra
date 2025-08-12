import React, { useState } from 'react';
import { reviewCode, AjentXFeedback } from '../services/api';

const getSeverityColor = (severity: AjentXFeedback['severity']) => {
  switch (severity) {
    case 'CRITICAL':
    case 'HIGH':
      return 'border-red-500 bg-red-50';
    case 'MEDIUM':
      return 'border-yellow-500 bg-yellow-50';
    case 'LOW':
      return 'border-blue-500 bg-blue-50';
    default:
      return 'border-gray-500 bg-gray-50';
  }
};

const AjentXCodeReviewer: React.FC = () => {
  const [code, setCode] = useState('');
  const [feedback, setFeedback] = useState<AjentXFeedback[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleReview = async () => {
    try {
      setIsLoading(true);
      setError(null);
      const result = await reviewCode(code);
      setFeedback(result);
    } catch (err) {
      setError('Failed to get code review.');
      setFeedback([]); // Clear previous feedback on error
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div>
      <textarea
        className="w-full h-64 p-2 border rounded font-mono bg-gray-900 text-gray-100"
        value={code}
        onChange={(e) => setCode(e.target.value)}
        placeholder="Paste your code here for review..."
      />
      <button
        onClick={handleReview}
        disabled={isLoading || !code.trim()}
        className="mt-4 px-4 py-2 bg-indigo-600 text-white rounded hover:bg-indigo-700 disabled:bg-gray-400"
      >
        {isLoading ? 'Analyzing...' : 'Review Code'}
      </button>

      {error && <div className="mt-4 p-2 text-red-700 bg-red-100 border border-red-400 rounded">{error}</div>}

      <div className="mt-6">
        <h3 className="text-lg font-semibold mb-2">Review Feedback:</h3>
        {isLoading ? (
          <p>Loading feedback...</p>
        ) : feedback.length > 0 ? (
          <div className="space-y-4">
            {feedback.map((item, index) => (
              <div key={index} className={`p-4 border-l-4 rounded-r-lg ${getSeverityColor(item.severity)}`}>
                <div className="flex justify-between items-center">
                    <span className="font-bold text-gray-800">{item.category}</span>
                    <span className="text-sm font-medium text-gray-600">Line: {item.line_number}</span>
                </div>
                <p className="text-sm text-gray-700 mt-1">{item.message}</p>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-gray-500">No feedback to display. Submit some code for review.</p>
        )}
      </div>
    </div>
  );
};

export default AjentXCodeReviewer;
