import axios from 'axios';
import { Course, UserCreate } from '../types';

// Force proxy in dev to avoid CORS and container hostnames
const API_BASE_URL = '/api';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
});

// Dedicated client for user service to bypass gateway for registration flow
const USER_API_BASE_URL = '/api';

const userApiClient = axios.create({ baseURL: USER_API_BASE_URL });

// Add a request interceptor to include the token in headers
const attachAuthInterceptor = (instance: typeof apiClient) =>
  instance.interceptors.request.use(
    (config) => {
      const token = localStorage.getItem('authToken');
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
      return config;
    },
    (error) => {
      return Promise.reject(error);
    }
  );

attachAuthInterceptor(apiClient);
attachAuthInterceptor(userApiClient);

export const login = async (username: string, password: string): Promise<string> => {
  const params = new URLSearchParams();
  params.append('username', username);
  params.append('password', password);

  const response = await apiClient.post('/token', params, {
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded',
    },
  });

  const { access_token } = response.data;
  localStorage.setItem('authToken', access_token);
  return access_token;
};

export const logout = () => {
  localStorage.removeItem('authToken');
  // No need to update axios headers here, interceptor handles it on next request
};

export const register = async (userData: UserCreate): Promise<any> => {
  // Call user service directly to align with backend /register endpoint
  const response = await userApiClient.post('/register', userData);
  return response.data;
};

export const getCourses = async (): Promise<Course[]> => {
  try {
    const response = await apiClient.get('/courses');
    return response.data;
  } catch (err: any) {
    const status = err?.response?.status;
    // In user-service-only dev mode, the courses endpoint may not exist.
    // Treat missing/unavailable courses service as empty list.
    if (status === 404 || status === 502 || status === 503) {
      return [];
    }
    throw err;
  }
};

export interface CourseCreatePayload {
  title: string;
  description: string;
  url: string;
  instructor?: string;
  price?: number;
  currency?: string;
  difficulty_level?: string;
  category?: string;
  platform?: string;
}

export const addCourse = async (course: CourseCreatePayload): Promise<Course[]> => {
  // Backend expects a list payload; send single-item array
  const response = await apiClient.post('/courses', [course]);
  return response.data;
};

// MCP-related API functions
export interface MCPToolRequest {
  server_name: string;
  tool_name: string;
  arguments: Record<string, any>;
}

export interface MCPToolResponse {
  success: boolean;
  result: any;
  error?: string;
}

export interface MCPTool {
  name: string;
  description: string;
  input_schema: Record<string, any>;
}

export interface MCPResource {
  uri: string;
  name: string;
  description: string;
  mime_type: string;
  resource_type: string;
  metadata: Record<string, any>;
  last_modified: string;
}

// List available MCP servers
export const getMCPServers = async (): Promise<string[]> => {
  const response = await apiClient.get('/mcp/servers');
  return response.data;
};

// List tools for a specific MCP server
export const getMCPServerTools = async (serverName: string): Promise<MCPTool[]> => {
  const response = await apiClient.get(`/mcp/servers/${serverName}/tools`);
  return response.data;
};

// List resources for a specific MCP server
export const getMCPServerResources = async (serverName: string): Promise<MCPResource[]> => {
  const response = await apiClient.get(`/mcp/servers/${serverName}/resources`);
  return response.data;
};

// Execute an MCP tool
export const executeMCPTool = async (request: MCPToolRequest): Promise<MCPToolResponse> => {
  const response = await apiClient.post('/mcp/execute', request);
  return response.data;
};

// Convenience function for generating quizzes
export const generateQuiz = async (
  courseContent: string,
  questionCount: number = 5,
  difficulty: string = 'medium',
  questionTypes: string[] = ['multiple_choice']
): Promise<MCPToolResponse> => {
  const response = await apiClient.post('/mcp/assessment/generate-quiz', {
    course_content: courseContent,
    question_count: questionCount,
    difficulty,
    question_types: questionTypes
  });
  return response.data;
};

// Convenience function for evaluating assessments
export const evaluateAssessment = async (
  questions: any[],
  responses: any[]
): Promise<MCPToolResponse> => {
  const response = await apiClient.post('/mcp/assessment/evaluate', {
    questions,
    responses
  });
  return response.data;
};

// Get course recommendations (existing endpoint)
export const getCourseRecommendations = async (
  courseUrl: string,
  topN: number = 5
): Promise<Course[]> => {
  const encodedUrl = encodeURIComponent(courseUrl);
  const response = await apiClient.get(`/recommendations/${encodedUrl}/recommendations?top_n=${topN}`);
  return response.data;
};

// Generate LLM content (existing endpoint)
export interface LLMQuery {
  user_question: string;
  context?: string;
  max_tokens?: number;
  temperature?: number;
}

export interface LLMResponse {
  content: string;
  model_id: string;
  usage?: {
    prompt_tokens: number;
    completion_tokens: number;
    total_tokens: number;
  };
}

export const generateLLMContent = async (query: LLMQuery): Promise<LLMResponse> => {
  const response = await apiClient.post('/llm/generate', query);
  return response.data;
};


// Ajent X Code Review
export interface AjentXFeedback {
  file_path: string;
  line_number: number;
  severity: 'INFO' | 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  category: string;
  message: string;
}

export const reviewCode = async (code: string): Promise<AjentXFeedback[]> => {
  const response = await apiClient.post('/ajent-x/review', { code });
  return response.data;
};

export default apiClient;
