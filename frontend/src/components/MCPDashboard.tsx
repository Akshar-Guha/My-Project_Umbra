import React, { useState } from 'react';
import QuizGenerator from './QuizGenerator';
import CourseRecommendations from './CourseRecommendations';
import LLMContentGenerator from './LLMContentGenerator';
import AjentXCodeReviewer from './AjentXCodeReviewer';

type ActiveTab = 'quiz' | 'recommendations' | 'llm' | 'ajentx';

const MCPDashboard: React.FC = () => {
  const [activeTab, setActiveTab] = useState<ActiveTab>('quiz');

  const tabs = [
    {
      id: 'quiz' as ActiveTab,
      name: 'Quiz Generator',
      description: 'Generate AI-powered quizzes from course content',
      icon: '📝'
    },
    {
      id: 'recommendations' as ActiveTab,
      name: 'Course Recommendations',
      description: 'Get personalized course recommendations',
      icon: '🎯'
    },
    {
      id: 'llm' as ActiveTab,
      name: 'AI Content Generator',
      description: 'Generate educational content using AI',
      icon: '🤖'
    },
    {
      id: 'ajentx' as ActiveTab,
      name: 'Ajent X Code Review',
      description: 'Get AI-powered code quality analysis',
      icon: '🔬'
    }
  ];

  const renderActiveComponent = () => {
    switch (activeTab) {
      case 'quiz':
        return <QuizGenerator />;
      case 'recommendations':
        return <CourseRecommendations />;
      case 'llm':
        return <LLMContentGenerator />;
      case 'ajentx':
        return <AjentXCodeReviewer />;
      default:
        return <QuizGenerator />;
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="py-6">
            <h1 className="text-3xl font-bold text-gray-900">
              Mission Control Platform
            </h1>
            <p className="mt-2 text-gray-600">
              Explore AI-powered educational tools and features
            </p>
          </div>
        </div>
      </div>

      {/* Navigation Tabs */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <div className="bg-white rounded-lg shadow-sm border">
          <div className="border-b border-gray-200">
            <nav className="-mb-px flex space-x-8 px-6">
              {tabs.map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`py-4 px-1 border-b-2 font-medium text-sm whitespace-nowrap ${
                    activeTab === tab.id
                      ? 'border-indigo-500 text-indigo-600'
                      : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }`}
                >
                  <span className="mr-2">{tab.icon}</span>
                  {tab.name}
                </button>
              ))}
            </nav>
          </div>

          {/* Tab Description */}
          <div className="px-6 py-4 bg-gray-50 border-b">
            <p className="text-sm text-gray-600">
              {tabs.find(tab => tab.id === activeTab)?.description}
            </p>
          </div>

          {/* Active Component */}
          <div className="p-6">
            {renderActiveComponent()}
          </div>
        </div>
      </div>
    </div>
  );
};

export default MCPDashboard;
