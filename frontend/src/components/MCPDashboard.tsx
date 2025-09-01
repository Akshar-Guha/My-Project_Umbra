import React, { useState } from 'react';
import QuizGenerator from './QuizGenerator';
import { addCourse, CourseCreatePayload } from '../services/api';
import CourseRecommendations from './CourseRecommendations';
import LLMContentGenerator from './LLMContentGenerator';
import AjentXCodeReviewer from './AjentXCodeReviewer';

type ActiveTab = 'quiz' | 'recommendations' | 'llm' | 'ajentx';

const MCPDashboard: React.FC = () => {
  const [activeTab, setActiveTab] = useState<ActiveTab>('quiz');
  const [addCourseOpen, setAddCourseOpen] = useState(false);
  const [newCourse, setNewCourse] = useState<CourseCreatePayload>({
    title: '',
    description: '',
    url: ''
  });
  const [addCourseError, setAddCourseError] = useState<string | null>(null);
  const [addCourseLoading, setAddCourseLoading] = useState(false);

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
          <div className="px-6 py-4 bg-gray-50 border-b flex items-center justify-between">
            <p className="text-sm text-gray-600">
              {tabs.find(tab => tab.id === activeTab)?.description}
            </p>
            <button
              onClick={() => setAddCourseOpen(true)}
              className="px-3 py-1 text-sm font-medium text-white bg-green-600 rounded hover:bg-green-700"
            >
              + Add Course
            </button>
          </div>

          {/* Add Course Modal */}
          {addCourseOpen && (
            <div className="p-6 border-b">
              <h3 className="text-lg font-semibold mb-4">Add Course</h3>
              <div className="grid gap-4 md:grid-cols-2">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Title</label>
                  <input className="w-full border rounded px-3 py-2" value={newCourse.title} onChange={e=>setNewCourse({...newCourse, title:e.target.value})} />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">URL</label>
                  <input className="w-full border rounded px-3 py-2" value={newCourse.url} onChange={e=>setNewCourse({...newCourse, url:e.target.value})} />
                </div>
                <div className="md:col-span-2">
                  <label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
                  <textarea className="w-full border rounded px-3 py-2" rows={3} value={newCourse.description} onChange={e=>setNewCourse({...newCourse, description:e.target.value})} />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Instructor</label>
                  <input className="w-full border rounded px-3 py-2" value={newCourse.instructor||''} onChange={e=>setNewCourse({...newCourse, instructor:e.target.value})} />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Difficulty</label>
                  <select className="w-full border rounded px-3 py-2" value={newCourse.difficulty_level||''} onChange={e=>setNewCourse({...newCourse, difficulty_level:e.target.value})}>
                    <option value=""/> 
                    <option value="Beginner">Beginner</option>
                    <option value="Intermediate">Intermediate</option>
                    <option value="Advanced">Advanced</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Category</label>
                  <input className="w-full border rounded px-3 py-2" value={newCourse.category||''} onChange={e=>setNewCourse({...newCourse, category:e.target.value})} />
                </div>
              </div>
              {addCourseError && <p className="text-red-600 mt-3 text-sm">{addCourseError}</p>}
              <div className="mt-4 flex gap-2">
                <button
                  onClick={async ()=>{
                    setAddCourseError(null);
                    if(!newCourse.title.trim()||!newCourse.url.trim()||!newCourse.description.trim()){
                      setAddCourseError('Title, URL and Description are required');
                      return;
                    }
                    setAddCourseLoading(true);
                    try{
                      await addCourse(newCourse);
                      setAddCourseOpen(false);
                      setNewCourse({title:'',description:'',url:''});
                    }catch(e){
                      setAddCourseError('Failed to add course');
                      console.error(e);
                    }finally{
                      setAddCourseLoading(false);
                    }
                  }}
                  className="px-4 py-2 bg-indigo-600 text-white rounded hover:bg-indigo-700 disabled:bg-gray-400"
                  disabled={addCourseLoading}
                >
                  {addCourseLoading? 'Saving...' : 'Save Course'}
                </button>
                <button onClick={()=>setAddCourseOpen(false)} className="px-4 py-2 bg-gray-200 rounded">Cancel</button>
              </div>
            </div>
          )}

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
