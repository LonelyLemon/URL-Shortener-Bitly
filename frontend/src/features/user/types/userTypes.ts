export interface User {
    user_id: string;
    username: string;
    email: string;
    password?: string;
};

export interface Signup {
    username: string;
    email: string;
    password: string;
}

export interface UserUpdate {
    username?: string;
    password?: string;
    new_password?: string;
};