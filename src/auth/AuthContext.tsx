import {
  createContext,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";

// Production backend URL comes from Vite environment variables.
// Localhost is used only when running locally without a configured URL.
const API_BASE_URL = (
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000"
).replace(/\/+$/, "");

export type UserRole = "farmer" | "worker";

export interface User {
  id: number;
  name: string;
  phone: string;
  role: UserRole;
  labourer_id: number | null;
}

interface LoginResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface RegisterData {
  name: string;
  phone: string;
  password: string;
  role: UserRole;
  state?: string;
  district?: string;
  village?: string;
  skills?: string;
  experience?: number;
  daily_wage?: number;
}

interface AuthContextType {
  user: User | null;
  token: string | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  login: (phone: string, password: string) => Promise<void>;
  register: (data: RegisterData) => Promise<void>;
  logout: () => void;
  authFetch: (
    endpoint: string,
    options?: RequestInit
  ) => Promise<Response>;
}

const AuthContext = createContext<AuthContextType | undefined>(
  undefined
);

// Safely read API responses, including non-JSON error responses.
async function readResponse(response: Response) {
  const text = await response.text();

  if (!text) {
    return {};
  }

  try {
    return JSON.parse(text);
  } catch {
    return { detail: text };
  }
}

function getErrorMessage(error: unknown): string {
  if (error instanceof TypeError) {
    return "Unable to connect to the server. Please check your internet connection and backend availability.";
  }

  return error instanceof Error
    ? error.message
    : "Something went wrong. Please try again.";
}

export function AuthProvider({
  children,
}: {
  children: ReactNode;
}) {
  const [user, setUser] = useState<User | null>(null);

  const [token, setToken] = useState<string | null>(
    () => sessionStorage.getItem("access_token")
  );

  const [isLoading, setIsLoading] = useState(true);

  // Restore and validate an existing login session.
  useEffect(() => {
    let active = true;

    async function restoreSession() {
      if (!token) {
        setIsLoading(false);
        return;
      }

      try {
        const response = await fetch(
          `${API_BASE_URL}/api/auth/me`,
          {
            headers: {
              Authorization: `Bearer ${token}`,
            },
          }
        );

        if (!response.ok) {
          throw new Error("Session expired. Please log in again.");
        }

        const userData: User = await readResponse(response);

        if (active) {
          setUser(userData);
        }
      } catch {
        sessionStorage.removeItem("access_token");

        if (active) {
          setToken(null);
          setUser(null);
        }
      } finally {
        if (active) {
          setIsLoading(false);
        }
      }
    }

    restoreSession();

    return () => {
      active = false;
    };
  }, [token]);

  // Login
  async function login(
    phone: string,
    password: string
  ): Promise<void> {
    try {
      const response = await fetch(
        `${API_BASE_URL}/api/auth/login`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            phone: phone.trim(),
            password,
          }),
        }
      );

      const data = await readResponse(response);

      if (!response.ok) {
        throw new Error(
          data.detail || data.message || "Login failed."
        );
      }

      const result = data as LoginResponse;

      if (!result.access_token || !result.user) {
        throw new Error("Invalid login response from server.");
      }

      sessionStorage.setItem(
        "access_token",
        result.access_token
      );

      setUser(result.user);
      setToken(result.access_token);
    } catch (error) {
      throw new Error(getErrorMessage(error));
    }
  }

  // Register and automatically log in.
  async function register(data: RegisterData): Promise<void> {
    try {
      const response = await fetch(
        `${API_BASE_URL}/api/auth/register`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify(data),
        }
      );

      const result = await readResponse(response);

      if (!response.ok) {
        throw new Error(
          result.detail ||
          result.message ||
          "Registration failed."
        );
      }

      // Automatically log in after successful registration.
      await login(data.phone, data.password);
    } catch (error) {
      throw new Error(getErrorMessage(error));
    }
  }

  // Logout
  function logout(): void {
    sessionStorage.removeItem("access_token");
    setToken(null);
    setUser(null);
  }

  // Authenticated API requests
  async function authFetch(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<Response> {
    if (!token) {
      throw new Error("Please log in first.");
    }

    const headers = new Headers(options.headers);

    headers.set("Authorization", `Bearer ${token}`);

    if (
      options.body &&
      !(options.body instanceof FormData) &&
      !headers.has("Content-Type")
    ) {
      headers.set("Content-Type", "application/json");
    }

    try {
      const normalizedEndpoint = endpoint.startsWith("/")
        ? endpoint
        : `/${endpoint}`;

      const response = await fetch(
        `${API_BASE_URL}${normalizedEndpoint}`,
        {
          ...options,
          headers,
        }
      );

      if (response.status === 401) {
        logout();

        throw new Error(
          "Your session has expired. Please log in again."
        );
      }

      return response;
    } catch (error) {
      throw new Error(getErrorMessage(error));
    }
  }

  const value = useMemo(
    () => ({
      user,
      token,
      isLoading,
      isAuthenticated: !!user && !!token,
      login,
      register,
      logout,
      authFetch,
    }),
    [user, token, isLoading]
  );

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

// Custom hook
export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error(
      "useAuth must be used inside AuthProvider"
    );
  }

  return context;
}