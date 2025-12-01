import { create } from 'zustand';

interface Student {
  id: number;
  student_id: string;
  first_name: string;
  last_name: string;
  grade_level: number;
}

interface ReportTemplate {
  id: number;
  student_id: string;
  include_grades: boolean;
  include_attendance: boolean;
  include_behavior: boolean;
  include_sports: boolean;
  include_clubs: boolean;
  include_hobbies: boolean;
  include_awards: boolean;
  include_comments: boolean;
  custom_fields: Record<string, any>;
}

interface GeneratedReport {
  id: number;
  student_id: string;
  report_data: Record<string, any>;
  generated_at: string;
  is_modified: boolean;
  modified_at?: string;
  modified_by?: string;
}

interface AppState {
  students: Student[];
  selectedStudent: Student | null;
  currentTemplate: ReportTemplate | null;
  reports: GeneratedReport[];
  
  setStudents: (students: Student[]) => void;
  setSelectedStudent: (student: Student | null) => void;
  setCurrentTemplate: (template: ReportTemplate | null) => void;
  setReports: (reports: GeneratedReport[]) => void;
}

export const useStore = create<AppState>((set) => ({
  students: [],
  selectedStudent: null,
  currentTemplate: null,
  reports: [],
  
  setStudents: (students) => set({ students }),
  setSelectedStudent: (student) => set({ selectedStudent: student }),
  setCurrentTemplate: (template) => set({ currentTemplate: template }),
  setReports: (reports) => set({ reports }),
}));