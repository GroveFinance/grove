import { toast } from "sonner";

type ApiError = Error & { status?: number };

/** Show a toast for a failed API call, using the server's message when there is one. */
export function toastApiError(err: unknown, title = "Request failed"): void {
  const error = err as ApiError;
  if (error?.status === 429) {
    toast.warning("Please wait a moment", { description: error.message, duration: 5000 });
    return;
  }
  toast.error(title, {
    description: error instanceof Error ? error.message : "An unexpected error occurred",
    duration: 5000,
  });
}
