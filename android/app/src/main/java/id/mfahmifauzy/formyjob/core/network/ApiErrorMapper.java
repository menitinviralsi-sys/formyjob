package id.mfahmifauzy.formyjob.core.network;

import android.text.TextUtils;

import com.google.gson.JsonObject;
import com.google.gson.JsonParseException;
import com.google.gson.JsonParser;

import java.io.IOException;
import java.net.SocketTimeoutException;

import id.mfahmifauzy.formyjob.core.common.AppError;
import retrofit2.HttpException;
import retrofit2.Response;

public final class ApiErrorMapper {
    private ApiErrorMapper() {}

    public static AppError map(Throwable throwable) {
        if (throwable instanceof SocketTimeoutException) {
            return new AppError(AppError.Kind.TIMEOUT, "Waktu koneksi habis. Periksa jaringan Anda.");
        }
        if (throwable instanceof IOException) {
            return new AppError(AppError.Kind.NETWORK, "Tidak dapat terhubung ke server FormyJob.");
        }
        if (throwable instanceof HttpException) {
            HttpException httpException = (HttpException) throwable;
            int code = httpException.code();
            String message = parseResponse(httpException.response());
            if (code == 401) {
                return new AppError(AppError.Kind.UNAUTHORIZED, "Sesi login tidak valid.");
            }
            if (code == 422) {
                return new AppError(AppError.Kind.VALIDATION, TextUtils.isEmpty(message)
                        ? "Data yang dikirim tidak valid."
                        : message);
            }
            if (code >= 500) {
                return new AppError(AppError.Kind.SERVER, "Server FormyJob sedang tidak tersedia.");
            }
            return new AppError(AppError.Kind.UNKNOWN, TextUtils.isEmpty(message)
                    ? "Permintaan tidak dapat diproses."
                    : message);
        }
        return new AppError(AppError.Kind.UNKNOWN,
                TextUtils.isEmpty(throwable.getMessage())
                        ? "Terjadi kesalahan yang tidak diketahui."
                        : throwable.getMessage());
    }

    public static String revisionConflictMessage(Response<?> response) {
        if (response == null || response.errorBody() == null) {
            return null;
        }
        try {
            JsonObject json = JsonParser.parseString(response.errorBody().string())
                    .getAsJsonObject();
            if (!json.has("error_code")
                    || !"REVISION_CONFLICT".equals(json.get("error_code").getAsString())
                    || !json.has("base_revision")
                    || !json.has("server_revision")) {
                return null;
            }
            return "Data berubah di server (revisi lokal "
                    + json.get("base_revision").getAsInt()
                    + ", revisi server "
                    + json.get("server_revision").getAsInt()
                    + "). Muat ulang sebelum mencoba kembali.";
        } catch (IOException | JsonParseException | IllegalStateException
                 | NumberFormatException exception) {
            return null;
        }
    }

    private static String parseResponse(Response<?> response) {
        if (response == null || response.errorBody() == null) {
            return "";
        }
        try {
            String body = response.errorBody().string();
            JsonObject json = JsonParser.parseString(body).getAsJsonObject();
            if (json.has("detail")) {
                if (json.get("detail").isJsonPrimitive()) {
                    return json.get("detail").getAsString();
                }
                return "Permintaan tidak valid.";
            }
        } catch (Exception ignored) {
        }
        return "";
    }
}
