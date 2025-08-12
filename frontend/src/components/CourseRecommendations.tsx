import React, { useState } from 'react';
import { getCourseRecommendations } from '../services/api';
import { Course } from '../types';

const CourseRecommendations: React.FC = () => {
  const [courseUrl, setCourseUrl] = useState('');
  const [topN, setTopN] = useState(5);
  const [loading, setLoading] = useState(false);
  const [recommendations, setRecommendations] = useState<Course[]>([]);
  const [error, setError] = useState<string | null>(null);

  const handleGetRecommendations = async () => {
    if (!courseUrl.trim()) {
      setError('Please enter a course URL');
      return;
    }

    setLoading(true);
    setError(null);
    setRecommendations([]);

    try {
      const results = await getCourseRecommendations(courseUrl, topN);
      setRecommendations(results);
    } catch (err) {
      setError('Failed to get course recommendations');
      console.error('Recommendations error:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto p-6 bg-white rounded-lg shadow-lg">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">Course Recommendations</h2>
      
      {/* Input Form */}
      <div className="space-y-4 mb-6">
        <div>
          <label htmlFor="courseUrl" className="block text-sm font-medium text-gray-700 mb-2">
            Course URL
          </label>
          <input
            type="url"
            id="courseUrl"
            value={courseUrl}
            onChange={(e) => setCourseUrl(e.target.value)}
            placeholder="Enter the URL of a course to get similar recommendations..."
            className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
          />
        </div>

        <div>
          <label htmlFor="topN" className="block text-sm font-medium text-gray-700 mb-2">
            Number of Recommendations
          </label>
          <select
            id="topN"
            value={topN}
            onChange={(e) => setTopN(parseInt(e.target.value))}
            className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500"
          >
            {[3, 5, 7, 10].map(num => (
              <option key={num} value={num}>{num} recommendations</option>
            ))}
          </select>
        </div>

        <button
          onClick={handleGetRecommendations}
          disabled={loading || !courseUrl.trim()}
          className="w-full px-4 py-2 font-medium text-white bg-indigo-600 rounded-md hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:bg-gray-400"
        >
          {loading ? 'Getting Recommendations...' : 'Get Recommendations'}
        </button>
      </div>

      {/* Error Display */}
      {error && (
        <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-md">
          <p className="text-red-600">{error}</p>
        </div>
      )}

      {/* Recommendations Display */}
      {recommendations.length > 0 && (
        <div className="space-y-4">
          <h3 className="text-lg font-semibold text-gray-900">
            Recommended Courses ({recommendations.length})
          </h3>
          
          <div className="grid gap-4">
            {recommendations.map((course, index) => (
              <div key={index} className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow">
                <div className="flex justify-between items-start mb-2">
                  <h4 className="text-lg font-medium text-gray-900 flex-1">
                    {course.title}
                  </h4>
                  {course.price && (
                    <span className="text-lg font-bold text-green-600 ml-4">
                      {course.currency || '$'}{course.price}
                    </span>
                  )}
                </div>
                
                {course.instructor && (
                  <p className="text-sm text-gray-600 mb-2">
                    <span className="font-medium">Instructor:</span> {course.instructor}
                  </p>
                )}
                
                {course.description && (
                  <p className="text-gray-700 mb-3 line-clamp-3">
                    {course.description}
                  </p>
                )}
                
                <div className="flex flex-wrap gap-2 mb-3">
                  {course.difficulty_level && (
                    <span className={`px-2 py-1 text-xs font-medium rounded-full ${
                      course.difficulty_level === 'Beginner' ? 'bg-green-100 text-green-800' :
                      course.difficulty_level === 'Intermediate' ? 'bg-yellow-100 text-yellow-800' :
                      'bg-red-100 text-red-800'
                    }`}>
                      {course.difficulty_level}
                    </span>
                  )}
                  
                  {course.category && (
                    <span className="px-2 py-1 text-xs font-medium bg-blue-100 text-blue-800 rounded-full">
                      {course.category}
                    </span>
                  )}
                  
                  {course.platform && (
                    <span className="px-2 py-1 text-xs font-medium bg-purple-100 text-purple-800 rounded-full">
                      {course.platform}
                    </span>
                  )}
                </div>
                
                {course.url && (
                  <a
                    href={course.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center px-3 py-1 text-sm font-medium text-indigo-600 hover:text-indigo-800 hover:underline"
                  >
                    View Course
                    <svg className="ml-1 w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" />
                    </svg>
                  </a>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default CourseRecommendations;
