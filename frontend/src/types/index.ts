export interface User {
  id: number;
  email: string;
  role: 'admin' | 'donor' | 'hospital';
  is_active: boolean;
}

export interface Donor {
  id: number;
  user_id: number;
  first_name: string;
  last_name: string;
  date_of_birth: string;
  blood_group: string;
  phone: string;
  address?: string;
  city: string;
  state: string;
  pincode?: string;
  latitude?: number;
  longitude?: number;
  last_donation_date?: string;
  is_available: boolean;
  medical_notes?: string;
  created_at: string;
}

export interface Hospital {
  id: number;
  user_id: number;
  name: string;
  phone: string;
  address?: string;
  city: string;
  state: string;
  pincode?: string;
  license_number?: string;
  contact_person?: string;
  created_at: string;
}

export interface BloodInventory {
  id: number;
  blood_group: string;
  quantity_ml: number;
  donation_id?: number;
  expiry_date: string;
  status: string;
  created_at: string;
}

export interface Donation {
  id: number;
  donor_id: number;
  request_id?: number;
  blood_group: string;
  quantity_ml: number;
  donation_date?: string;
  camp_id?: number;
  status: 'pending' | 'on_the_way' | 'completed' | 'rejected';
  hemoglobin_level?: number;
  notes?: string;
  created_at: string;
}

export interface BloodRequest {
  id: number;
  hospital_id: number;
  blood_group: string;
  quantity_ml: number;
  is_emergency: boolean;
  urgency: string;
  status: string;
  patient_name?: string;
  patient_age?: number;
  diagnosis?: string;
  requested_date?: string;
  fulfilled_date?: string;
  notes?: string;
  created_at: string;
}

export interface EmergencyAlert {
  id: number;
  request_id: number;
  donor_id: number;
  alert_type: string;
  alert_status: string;
  sent_at: string;
  message?: string;
}

export interface DonorResponse {
  id: number;
  alert_id: number;
  donor_id: number;
  response: string;
  response_time?: string;
  estimated_arrival_minutes?: number;
  notes?: string;
  created_at: string;
}

export interface ConfirmedDonor {
  id: number;
  request_id: number;
  donor_id: number;
  donation_id?: number;
  status: string;
  confirmed_at: string;
  notes?: string;
  created_at: string;
}

export interface BloodCamp {
  id: number;
  name: string;
  description?: string;
  address: string;
  city: string;
  state: string;
  pincode?: string;
  camp_date: string;
  start_time: string;
  end_time: string;
  organizer?: string;
  contact_phone?: string;
  status: string;
  max_capacity?: number;
  created_at: string;
}

export interface DashboardStats {
  total_donors: number;
  total_hospitals: number;
  total_units_available: number;
  total_donations: number;
  total_requests: number;
  pending_requests: number;
  emergency_requests: number;
  upcoming_camps: number;
}
