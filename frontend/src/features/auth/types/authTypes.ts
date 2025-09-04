export interface AuthResponse {
    access_token: string;
    refresh_token: string;
    token_type: string;
};

export interface LoginCredentials {
    email: string;
    password: string;
}

export interface LoginVerify {
    user_id: string;
    code: string;
    remember?: boolean;
}