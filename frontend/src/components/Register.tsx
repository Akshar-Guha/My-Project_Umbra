import React, { useState } from 'react';
import { register } from '../services/api';


interface RegisterProps {
  onRegisterSuccess: () => void;
}

// Minimal user creation interface for registration
interface MinimalUserCreate {
  user_identifier: string;
  password: string;
}

const Register: React.FC<RegisterProps> = ({ onRegisterSuccess }) => {
  const [formData, setFormData] = useState<MinimalUserCreate>({
    user_identifier: "",
    password: "",
  });
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

    const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { name, value } = e.target;
    setFormData(prevState => ({ ...prevState, [name]: value }));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);

    try {
      if (!formData.user_identifier.trim()) {
        setError('Username is required');
        return;
      }
      if (!formData.password || formData.password.length < 8) {
        setError('Password must be at least 8 characters');
        return;
      }
      await register(formData);
      onRegisterSuccess();
    } catch (err: any) {
      // Normalize backend error shapes (FastAPI/Pydantic may return arrays/objects)
      const data = err?.response?.data;
      const detail = data?.detail ?? data;
      let message = 'Registration failed';
      if (typeof detail === 'string') {
        message = detail;
      } else if (Array.isArray(detail)) {
        // pydantic v2 error list
        const msgs = detail.map((d: any) => d?.msg || d?.message || JSON.stringify(d)).filter(Boolean);
        if (msgs.length) message = msgs.join('; ');
      } else if (detail && typeof detail === 'object') {
        // Single error object
        message = detail.msg || detail.message || JSON.stringify(detail);
      } else if (err?.message) {
        message = err.message;
      }
      setError(String(message));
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
            <input type="password" name="password" value={formData.password} onChange={handleChange} required minLength={8} className="w-full px-3 py-2 mt-1 border border-gray-300 rounded-md shadow-sm" />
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
