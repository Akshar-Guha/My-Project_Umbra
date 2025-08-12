export interface UserCreate {
  user_identifier: string;
  password: string;
  learning_goals?: string;
  current_skill_level?: 'beginner' | 'intermediate' | 'advanced';
  preferred_learning_style?: 'visual' | 'auditory' | 'kinesthetic' | 'mixed';
  time_availability?: 'low' | 'medium' | 'high';
  career_field?: string;
}

export interface Course {
  id: number;
  title: string;
  description: string | null;
  url: string;
  instructor: string | null;
  price: number | null;
  currency: string | null;
  difficulty_level: string | null;
  category: string | null;
  platform: string | null;
  creation_date: string; // Assuming ISO date string
}
