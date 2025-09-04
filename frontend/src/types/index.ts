// API Response types
export interface ApiResponse<T> {
  data: T;
  message?: string;
  status: string;
}

// Health check response
export interface HealthCheckResponse {
  status: string;
  message: string;
}

// User types
export interface User {
  id: string;
  line_user_id?: string;
  display_name: string;
  email?: string;
  phone?: string;
  registration_source: 'line' | 'phone' | 'walk_in' | 'staff';
  created_at: string;
  updated_at: string;
}

// Service types
export interface Service {
  id: string;
  name: string;
  description: string;
  duration: number; // minutes
  price: number;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

// Staff types
export interface Staff {
  id: string;
  name: string;
  email: string;
  role: 'admin' | 'staff';
  is_active: boolean;
  services: Service[];
}

// Booking types
export interface Booking {
  id: string;
  user: User;
  service: Service;
  staff?: Staff;
  start_time: string;
  end_time: string;
  status: 'confirmed' | 'cancelled' | 'completed';
  booking_source: 'line' | 'phone' | 'walk_in' | 'staff';
  service_name_at_booking: string;
  service_price_at_booking: number;
  service_duration_at_booking: number;
  notes?: string;
  created_at: string;
  updated_at: string;
}

// Time slot types
export interface TimeSlot {
  start_time: string;
  end_time: string;
  available: boolean;
  staff: StaffInfo[];
}

export interface StaffInfo {
  id: string;
  name: string;
}

export interface AvailabilityMatrix {
  [date: string]: {
    [time: string]: TimeSlot;
  };
}

export interface AvailabilityMatrixResponse {
  service: Service;
  matrix: AvailabilityMatrix;
  slot_duration: number;
}