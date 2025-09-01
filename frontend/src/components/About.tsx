import React from 'react';

const About: React.FC = () => {
  return (
    <div className="max-w-3xl mx-auto p-6 bg-white rounded-lg shadow">
      <h2 className="text-2xl font-bold text-gray-900 mb-4">About Umbra Educational Data Platform</h2>
      <p className="text-gray-700 mb-3">
        Umbra is an event-driven microservices platform for personalized learning. It includes
        services for users, courses, recommendations, notifications, and an API gateway. AI tools
        (MCP/LLM) support quiz generation, analytics, and content creation.
      </p>
      <ul className="list-disc pl-6 text-gray-700 space-y-2">
        <li>Backend: FastAPI microservices with PostgreSQL, Redis, RabbitMQ</li>
        <li>Gateway: Reverse proxy + service discovery</li>
        <li>AI: MCP servers and LLM endpoints</li>
        <li>Frontend: React + Vite</li>
      </ul>
    </div>
  );
};

export default About;


