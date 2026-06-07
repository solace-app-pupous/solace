export interface CrisisHotline {
  id: number;
  name: string;
  organization: string;
  phone: string;
  description: string;
  website: string;
  is_24_7: boolean;
}

export interface EmergencyContact {
  id: number;
  name: string;
  relationship: string;
  phone: string;
  email: string;
  is_primary: boolean;
  created_at: string;
}

export interface PanicResponse {
  message: string;
  priority_contact: {
    type: string;
    name: string;
    phone: string;
    relationship?: string;
    organization?: string;
  } | null;
  crisis_hotlines: CrisisHotline[];
  personal_contacts: EmergencyContact[];
  reminders: string[];
}