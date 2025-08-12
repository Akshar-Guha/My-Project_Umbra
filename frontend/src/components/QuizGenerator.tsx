import React, { useState } from 'react';
import { generateQuiz, MCPToolResponse } from '../services/api';

interface Question {
  question: string;
  options?: string[];
  correct_answer: string;
  explanation?: string;
  difficulty: string;
  type: string;
}

interface Quiz {
  questions: Question[];
  metadata: {
    total_questions: number;
    difficulty: string;
    estimated_time: number;
  };
}

const QuizGenerator: React.FC = () => {
  const [courseContent, setCourseContent] = useState('');
  const [questionCount, setQuestionCount] = useState(5);
  const [difficulty, setDifficulty] = useState('medium');
  const [loading, setLoading] = useState(false);
  const [quiz, setQuiz] = useState<Quiz | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleGenerateQuiz = async () => {
    if (!courseContent.trim()) {
      setError('Please enter some course content');
      return;
    }

    setLoading(true);
    setError(null);
    setQuiz(null);

    try {
      const response: MCPToolResponse = await generateQuiz(
        courseContent,
        questionCount,
        difficulty,
        ['multiple_choice']
      );

      if (response.success) {
        setQuiz(response.result);
      } else {
        setError(response.error || 'Failed to generate quiz');
      }
    } catch (err) {
      setError('An error occurred while generating the quiz');
      console.error('Quiz generation error:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto p-6 bg-white rounded-lg shadow-lg">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">AI Quiz Generator</h2>
      
      {/* Input Form */}
      <div className="space-y-4 mb-6">
        <div>
          <label htmlFor="courseContent" className="block text-sm font-medium text-gray-700 mb-2">
            Course Content
          </label>
          <textarea
            id="courseContent"
            value={courseContent}
            onChange={(e) => setCourseContent(e.target.value)}
            placeholder="Enter the course content you want to generate quiz questions from..."
            className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
            rows={6}
          />
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label htmlFor="questionCount" className="block text-sm font-medium text-gray-700 mb-2">
              Number of Questions
            </label>
            <select
              id="questionCount"
              value={questionCount}
              onChange={(e) => setQuestionCount(parseInt(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
            >
              {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map(num => (
                <option key={num} value={num}>{num}</option>
              ))}
            </select>
          </div>

          <div>
            <label htmlFor="difficulty" className="block text-sm font-medium text-gray-700 mb-2">
              Difficulty Level
            </label>
            <select
              id="difficulty"
              value={difficulty}
              onChange={(e) => setDifficulty(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
            >
              <option value="easy">Easy</option>
              <option value="medium">Medium</option>
              <option value="hard">Hard</option>
            </select>
          </div>
        </div>

        <button
          onClick={handleGenerateQuiz}
          disabled={loading || !courseContent.trim()}
          className="w-full px-4 py-2 font-medium text-white bg-indigo-600 rounded-md hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:bg-gray-400"
        >
          {loading ? 'Generating Quiz...' : 'Generate Quiz'}
        </button>
      </div>

      {/* Error Display */}
      {error && (
        <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-md">
          <p className="text-red-600">{error}</p>
        </div>
      )}

      {/* Quiz Display */}
      {quiz && (
        <div className="space-y-6">
          <div className="bg-gray-50 p-4 rounded-md">
            <h3 className="text-lg font-semibold text-gray-900 mb-2">Quiz Generated Successfully!</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm text-gray-600">
              <div>
                <span className="font-medium">Questions:</span> {quiz.metadata.total_questions}
              </div>
              <div>
                <span className="font-medium">Difficulty:</span> {quiz.metadata.difficulty}
              </div>
              <div>
                <span className="font-medium">Estimated Time:</span> {quiz.metadata.estimated_time} minutes
              </div>
            </div>
          </div>

          <div className="space-y-4">
            {quiz.questions.map((question, index) => (
              <div key={index} className="border border-gray-200 rounded-md p-4">
                <div className="flex justify-between items-start mb-3">
                  <h4 className="text-lg font-medium text-gray-900">
                    Question {index + 1}
                  </h4>
                  <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                    question.difficulty === 'easy' ? 'bg-green-100 text-green-800' :
                    question.difficulty === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                    'bg-red-100 text-red-800'
                  }`}>
                    {question.difficulty}
                  </span>
                </div>
                
                <p className="text-gray-800 mb-4">{question.question}</p>
                
                {question.options && (
                  <div className="space-y-2 mb-4">
                    {question.options.map((option, optionIndex) => (
                      <div
                        key={optionIndex}
                        className={`p-2 rounded border ${
                          option === question.correct_answer
                            ? 'bg-green-50 border-green-200 text-green-800'
                            : 'bg-gray-50 border-gray-200'
                        }`}
                      >
                        <span className="font-medium">
                          {String.fromCharCode(65 + optionIndex)}.
                        </span> {option}
                        {option === question.correct_answer && (
                          <span className="ml-2 text-green-600 font-medium">✓ Correct</span>
                        )}
                      </div>
                    ))}
                  </div>
                )}
                
                {question.explanation && (
                  <div className="bg-blue-50 border border-blue-200 rounded p-3">
                    <p className="text-sm text-blue-800">
                      <span className="font-medium">Explanation:</span> {question.explanation}
                    </p>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default QuizGenerator;
