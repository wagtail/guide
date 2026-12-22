export interface SearchResult {
  id: number;
  title: string;
  search_description: string;
  full_url: string;
  parent_section: string;
}

export type Feedback = 'happy' | 'unhappy';

export interface FeedbackResponse {
  token: string;
}
