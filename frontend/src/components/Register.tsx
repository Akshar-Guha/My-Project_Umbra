import React, { useState } from 'react';
import { register } from '../services/api';
import { UserCreate } from '../types';

interface RegisterProps {
  onRegisterSuccess: () => void;
}

const Register: React.FC<RegisterProps> = ({ onRegisterSuccess }) => {
  const [formData, setFormData] = useState<UserCreate>({
    user_identifier: '',
    password: '',
    learning_goals: '',
    current_skill_level: 'beginner',
    preferred_learning_style: 'mixed',
    time_availability: 'medium',
    career_field: '',
  });
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>) => {
    const { name, value } = e.target;
    setFormData(prevState => ({ ...prevState, [name]: value }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);

    try {
      await register(formData);
      onRegisterSuccess();
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Registration failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex items-center justify-center min-h-screen bg-gray-100">
      <div className="w-full max-w-lg p-8 space-y-6 bg-white rounded-lg shadow-md">
        <h2 className="text-2xl font-bold text-center text-gray-800">Register</h2>
        <form onSubmit={handleSubmit} className="space-y-4">
          {/* User Identifier */}
          <div>
            <label htmlFor="user_identifier" className="text-sm font-medium text-gray-700">Username</label>
            <input type="text" name="user_identifier" value={formData.user_identifier} onChange={handleChange} required className="w-full px-3 py-2 mt-1 border border-gray-300 rounded-md shadow-sm" />
          </div>

          {/* Password */}
          <div>
            <label htmlFor="password" className="text-sm font-medium text-gray-700">Password</label>
            <input type="password" name="password" value={formData.password} onChange={handleChange} required className="w-full px-3 py-2 mt-1 border border-gray-300 rounded-md shadow-sm" />
          </div>

          {/* Career Field */}
          <div>
            <label htmlFor="career_field" className="text-sm font-medium text-gray-700">Target Career Field</label>
            <input type="text" name="career_field" value={formData.career_field} onChange={handleChange} className="w-full px-3 py-2 mt-1 border border-gray-300 rounded-md shadow-sm" />
          </div>

          {/* Learning Goals */}
          <div>
            <label htmlFor="learning_goals" className="text-sm font-medium text-gray-700">Learning Goals (optional, comma-separated)</label>
            <input type="text" name="learning_goals" value={formData.learning_goals} onChange={handleChange} className="w-full px-3 py-2 mt-1 border border-gray-300 rounded-md shadow-sm" />
          </div>

          {/* Skill Level */}
          <div>
            <label htmlFor="current_skill_level" className="text-sm font-medium text-gray-700">Current Skill Level</label>
            <select name="current_skill_level" value={formData.current_skill_level} onChange={handleChange} className="w-full px-3 py-2 mt-1 border border-gray-300 rounded-md shadow-sm">
              <option value="beginner">Beginner</option>
              <option value="intermediate">Intermediate</option>
              <option value="advanced">Advanced</option>
            </select>
          </div>

          {/* Learning Style */}
          <div>
            <label htmlFor="preferred_learning_style" className="text-sm font-medium text-gray-700">Preferred Learning Style</label>
            <select name="preferred_learning_style" value={formData.preferred_learning_style} onChange={handleChange} className="w-full px-3 py-2 mt-1 border border-gray-300 rounded-md shadow-sm">
              <option value="visual">Visual</option>
              <option value="auditory">Auditory</option>
              <option value="kinesthetic">Kinesthetic</option>
              <option value="mixed">Mixed</option>
            </select>
          </div>

          {/* Time Availability */}
          <div>
            <label htmlFor="time_availability" className="text-sm font-medium text-gray-700">Time Availability</label>
            <select name="time_availability" value={formData.time_availability} onChange={handleChange} className="w-full px-3 py-2 mt-1 border border-gray-300 rounded-md shadow-sm">
              <option value="low">Low (&lt; 5 hrs/week)</option>
              <option value="medium">Medium (5-10 hrs/week)</option>
              <option value="high">High (&gt; 10 hrs/week)</option>
            </select>
          </div>

          {error && <p className="text-sm text-red-600">{error}</p>}
          
          <button type="submit" disabled={loading} className="w-full px-4 py-2 font-medium text-white bg-indigo-600 rounded-md hover:bg-indigo-700 disabled:bg-gray-400">
            {loading ? 'Registering...' : 'Register'}
          </button>
          <p className="mt-4 text-sm text-center text-gray-600">
            Already have an account?{' '}
            <button type="button" onClick={() => (window as any).toggleAuthView()} className="font-medium text-indigo-600 hover:underline">
              Login
            </button>
          </p>
        </form>
      </div>
    </div>
  );
};

export default Register;
