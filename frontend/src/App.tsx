import { useEffect, useState } from 'react';
import { getCourses, logout } from './services/api';
import { Course } from './types';
import Login from './components/Login';
import Register from './components/Register';
import MCPDashboard from './components/MCPDashboard';
import About from './components/About';
import { AxiosError } from 'axios';

function App() {
  const [token, setToken] = useState<string | null>(localStorage.getItem('authToken'));
  const [courses, setCourses] = useState<Course[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [isRegistering, setIsRegistering] = useState(false);
  const [currentView, setCurrentView] = useState<'courses' | 'mcp' | 'about'>('courses');

  useEffect(() => {
    if (token) {
      const fetchCourses = async () => {
        try {
          setLoading(true);
          const data = await getCourses();
          setCourses(data);
          setError(null);
        } catch (err) {
          const axiosError = err as AxiosError;
          setError('Failed to fetch courses. Your session might be invalid.');
          console.error(axiosError);
          // If token is invalid, log the user out
          if (axiosError.response && axiosError.response.status === 401) {
            handleLogout();
          }
        } finally {
          setLoading(false);
        }
      };

      fetchCourses();
    } else {
      setLoading(false);
    }
  }, [token]);

  const handleLoginSuccess = (newToken: string) => {
    localStorage.setItem('authToken', newToken);
    setToken(newToken);
  };

    (window as any).toggleAuthView = () => setIsRegistering(prev => !prev);

  const handleLogout = () => {
    logout();
    setToken(null);
    setCourses([]); // Clear data on logout
  };

  const handleRegisterSuccess = () => {
    setIsRegistering(false); // Switch back to login view after successful registration
    // Optionally, you could automatically log the user in here.
  };

  if (!token) {
    return isRegistering ? (
      <Register onRegisterSuccess={handleRegisterSuccess} />
    ) : (
      <Login onLoginSuccess={handleLoginSuccess} />
    );
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50">
        <div className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
          <div className="px-4 py-6 sm:px-0">
            <div className="flex justify-between items-center mb-6">
              <h1 className="text-3xl font-bold text-gray-900">
                Umbra Educational Data Platform
              </h1>
              <div className="flex items-center space-x-4">
                <nav className="flex space-x-4">
                  <button
                    onClick={() => setCurrentView('courses')}
                    className={`px-3 py-2 text-sm font-medium rounded-md ${
                      currentView === 'courses'
                        ? 'bg-indigo-100 text-indigo-700'
                        : 'text-gray-500 hover:text-gray-700'
                    }`}
                  >
                    Courses
                  </button>
                  <button
                    onClick={() => setCurrentView('mcp')}
                    className={`px-3 py-2 text-sm font-medium rounded-md ${
                      currentView === 'mcp'
                        ? 'bg-indigo-100 text-indigo-700'
                        : 'text-gray-500 hover:text-gray-700'
                    }`}
                  >
                    AI Tools
                  </button>
                  <button
                    onClick={() => setCurrentView('about')}
                    className={`px-3 py-2 text-sm font-medium rounded-md ${
                      currentView === 'about'
                        ? 'bg-indigo-100 text-indigo-700'
                        : 'text-gray-500 hover:text-gray-700'
                    }`}
                  >
                    About
                  </button>
                </nav>
                <button
                  onClick={handleLogout}
                  className="px-4 py-2 text-sm font-medium text-white bg-red-600 rounded-md hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500"
                >
                  Logout
                </button>
              </div>
            </div>
            {error && <div className="p-4 mb-4 text-red-500 bg-red-100 border border-red-400 rounded">{error}</div>}
            {currentView === 'courses' ? (
              <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
                {courses.map((course) => (
                  <div key={course.id} className="p-4 border rounded-lg shadow-sm">
                    <h2 className="mb-2 text-xl font-semibold">{course.title}</h2>
                    <p className="mb-2 text-gray-700">{course.description}</p>
                    <p className="text-sm text-gray-500">Instructor: {course.instructor}</p>
                    <a 
                      href={course.url} 
                      target="_blank" 
                      rel="noopener noreferrer" 
                      className="inline-block mt-2 text-indigo-600 hover:underline">
                      Go to course
                    </a>
                  </div>
                ))}
              </div>
            ) : currentView === 'mcp' ? (
              <MCPDashboard />
            ) : (
              <About />
            )}
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
        <div className="px-4 py-6 sm:px-0">
          <div className="flex justify-between items-center mb-6">
            <h1 className="text-3xl font-bold text-gray-900">
              Umbra Educational Data Platform
            </h1>
            <div className="flex items-center space-x-4">
              <nav className="flex space-x-4">
                <button
                  onClick={() => setCurrentView('courses')}
                  className={`px-3 py-2 text-sm font-medium rounded-md ${
                    currentView === 'courses'
                      ? 'bg-indigo-100 text-indigo-700'
                      : 'text-gray-500 hover:text-gray-700'
                  }`}
                >
                  Courses
                </button>
                <button
                  onClick={() => setCurrentView('mcp')}
                  className={`px-3 py-2 text-sm font-medium rounded-md ${
                    currentView === 'mcp'
                      ? 'bg-indigo-100 text-indigo-700'
                      : 'text-gray-500 hover:text-gray-700'
                  }`}
                >
                  AI Tools
                </button>
              </nav>
              <button
                onClick={handleLogout}
                className="px-4 py-2 text-sm font-medium text-white bg-red-600 rounded-md hover:bg-red-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-red-500"
              >
                Logout
              </button>
            </div>
          </div>

          {error && (
            <div className="p-4 mb-4 text-red-500 bg-red-100 border border-red-400 rounded">
              {error}
            </div>
          )}

          {currentView === 'courses' ? (
            <div className="bg-white overflow-hidden shadow rounded-lg">
              <div className="px-4 py-5 sm:p-6">
                <h2 className="text-lg font-medium text-gray-900 mb-4">
                  Available Courses
                </h2>
                <div className="grid gap-4">
                  {courses.map((course, index) => (
                    <div key={index} className="border border-gray-200 rounded-lg p-4">
                      <h3 className="text-lg font-semibold text-gray-900">
                        {course.title}
                      </h3>
                      {course.description && (
                        <p className="text-gray-600 mt-2">{course.description}</p>
                      )}
                      {course.url && (
                        <a
                          href={course.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="text-indigo-600 hover:text-indigo-800 mt-2 inline-block"
                        >
                          View Course →
                        </a>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            </div>
          ) : currentView === 'mcp' ? (
            <MCPDashboard />
          ) : (
            <About />
          )}
        </div>
      </div>
    </div>
  );
}

export default App;
