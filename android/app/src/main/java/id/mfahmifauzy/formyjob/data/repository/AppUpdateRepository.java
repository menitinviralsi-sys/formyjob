package id.mfahmifauzy.formyjob.data.repository;

import java.io.IOException;
import java.net.SocketTimeoutException;

import id.mfahmifauzy.formyjob.core.common.AppError;
import id.mfahmifauzy.formyjob.core.update.AndroidReleaseValidator;
import id.mfahmifauzy.formyjob.core.update.InvalidUpdateMetadataException;
import id.mfahmifauzy.formyjob.data.remote.api.TuntasApi;
import id.mfahmifauzy.formyjob.data.remote.dto.AndroidReleaseDto;
import id.mfahmifauzy.formyjob.domain.model.AndroidRelease;
import retrofit2.Response;

public class AppUpdateRepository {
    private final TuntasApi publicApi;

    public AppUpdateRepository(TuntasApi publicApi) {
        this.publicApi = publicApi;
    }

    public AndroidRelease fetchLatestAndroidRelease() throws AppError {
        if (publicApi == null) {
            throw new AppError(AppError.Kind.CONFIGURATION,
                    "Layanan pembaruan belum tersedia.");
        }
        try {
            Response<AndroidReleaseDto> response =
                    publicApi.latestAndroidRelease().execute();
            if (!response.isSuccessful()) {
                throw mapHttpError(response.code());
            }
            AndroidReleaseDto dto = response.body();
            if (dto == null) {
                throw new AppError(AppError.Kind.VALIDATION,
                        "Informasi pembaruan tidak valid.");
            }
            try {
                return AndroidReleaseValidator.validate(dto);
            } catch (InvalidUpdateMetadataException exception) {
                throw new AppError(AppError.Kind.VALIDATION,
                        "Informasi pembaruan tidak valid.");
            }
        } catch (SocketTimeoutException exception) {
            throw new AppError(AppError.Kind.TIMEOUT,
                    "Waktu koneksi habis. Periksa jaringan Anda.");
        } catch (IOException exception) {
            throw new AppError(AppError.Kind.NETWORK,
                    "Tidak dapat terhubung ke server FormyJob.");
        } catch (AppError error) {
            throw error;
        } catch (RuntimeException exception) {
            throw new AppError(AppError.Kind.UNKNOWN,
                    "Informasi pembaruan tidak tersedia.");
        }
    }

    private static AppError mapHttpError(int statusCode) {
        if (statusCode == 404) {
            return new AppError(AppError.Kind.VALIDATION,
                    "Informasi pembaruan belum tersedia.");
        }
        if (statusCode >= 500) {
            return new AppError(AppError.Kind.SERVER,
                    "Server FormyJob sedang tidak tersedia.");
        }
        return new AppError(AppError.Kind.UNKNOWN,
                "Permintaan pembaruan tidak dapat diproses.");
    }
}
