import type { User, UserUpdate } from "../types/userTypes";
import type { Signup } from "../types/userTypes";
import { api } from "../../auth/api/authApi";

export const signup = async (credentials: Signup): Promise<User> => {
    const response = await api.post('/users/register', credentials);
    return response.data;
};

export const getUser = async (): Promise<User> => {
  const response = await api.get('/users/me');
  return response.data;
};

export const updateUser = async (update_data: UserUpdate): Promise<{ message: string | undefined}> => {
  const response = await api.put('/users/update-user', update_data);
  return response.data;
};

export const requestPasswordReset = async (email: string): Promise<void> => {
  const response = await api.post('/users/forget-password', {email});
  return response.data;
}

export const resetPassword = async (payload: {token: string, new_password: string, confirm_password: string}): Promise<void> => {
  const response = await api.post('/users/reset-password', payload);
  return response.data;
}