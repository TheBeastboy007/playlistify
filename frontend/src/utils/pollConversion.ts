import toast from "react-hot-toast";
import api from "@/services/api";

export async function pollConversionStatus(conversionId: string) {
  const toastId = toast.loading("Converting playlist...");
  const maxAttempts = 60;

  for (let i = 0; i < maxAttempts; i++) {
    await new Promise((r) => setTimeout(r, 2000));
    const { data } = await api.get(`/api/v1/conversions/${conversionId}`);

    if (data.status === "completed") {
      toast.success(
        `Done! ${data.matched_tracks}/${data.total_tracks} tracks matched`,
        { id: toastId },
      );
      return data;
    }
    if (data.status === "failed") {
      toast.error("Conversion failed. Check history for details.", { id: toastId });
      return data;
    }
  }

  toast("Conversion is still running. Check History for updates.", { id: toastId });
}
