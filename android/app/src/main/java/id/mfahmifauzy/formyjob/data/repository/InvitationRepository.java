package id.mfahmifauzy.formyjob.data.repository;

import android.text.TextUtils;

import java.util.List;
import java.util.UUID;

import id.mfahmifauzy.formyjob.core.common.AppError;
import id.mfahmifauzy.formyjob.core.network.ApiErrorMapper;
import id.mfahmifauzy.formyjob.data.remote.api.TuntasApi;
import id.mfahmifauzy.formyjob.data.remote.dto.InvitationAcceptRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.InvitationCreateRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.InvitationDto;
import id.mfahmifauzy.formyjob.data.remote.dto.RegistrationOtpRequest;
import id.mfahmifauzy.formyjob.data.remote.dto.RegistrationOtpVerifyRequest;
import retrofit2.Response;

public class InvitationRepository {
    private final TuntasApi api;

    public InvitationRepository(TuntasApi api) {
        this.api = api;
    }

    public InvitationDto create(
            String invitationType,
            String email,
            List<String> workspaceIds
    ) throws AppError {
        try {
            if (TextUtils.isEmpty(email) || workspaceIds == null
                    || workspaceIds.isEmpty()) {
                throw new AppError(
                        AppError.Kind.VALIDATION,
                        "Email dan workspace wajib diisi."
                );
            }
            Response<InvitationDto> response =
                    api.createInvitation(
                            invitationType,
                            new InvitationCreateRequest(
                                    email.trim(),
                                    workspaceIds
                            )
                    ).execute();
            if (!response.isSuccessful() || response.body() == null) {
                throw mapHttpResponse(response);
            }
            return response.body();
        } catch (AppError appError) {
            throw appError;
        } catch (Exception exception) {
            throw ApiErrorMapper.map(exception);
        }
    }

    public List<InvitationDto> list(String invitationType) throws AppError {
        try {
            Response<List<InvitationDto>> response =
                    api.listInvitations(invitationType).execute();
            if (!response.isSuccessful() || response.body() == null) {
                throw mapHttpResponse(response);
            }
            return response.body();
        } catch (AppError appError) {
            throw appError;
        } catch (Exception exception) {
            throw ApiErrorMapper.map(exception);
        }
    }

    public void resend(String invitationId) throws AppError {
        try {
            Response<okhttp3.ResponseBody> response =
                    api.resendInvitation(invitationId).execute();
            if (!response.isSuccessful()) {
                throw mapHttpResponse(response);
            }
        } catch (AppError appError) {
            throw appError;
        } catch (Exception exception) {
            throw ApiErrorMapper.map(exception);
        }
    }

    public void revoke(String invitationId) throws AppError {
        try {
            Response<okhttp3.ResponseBody> response =
                    api.revokeInvitation(invitationId).execute();
            if (!response.isSuccessful()) {
                throw mapHttpResponse(response);
            }
        } catch (AppError appError) {
            throw appError;
        } catch (Exception exception) {
            throw ApiErrorMapper.map(exception);
        }
    }

    public void requestInvitationOtp(String email) throws AppError {
        try {
            Response<okhttp3.ResponseBody> response =
                    api.requestInvitationOtp(
                            new RegistrationOtpRequest(email)
                    ).execute();
            if (!response.isSuccessful()) {
                throw mapHttpResponse(response);
            }
        } catch (AppError appError) {
            throw appError;
        } catch (Exception exception) {
            throw ApiErrorMapper.map(exception);
        }
    }

    public String verifyInvitationOtp(String email, String otp) throws AppError {
        try {
            Response<okhttp3.ResponseBody> response =
                    api.verifyInvitationOtp(
                            new RegistrationOtpVerifyRequest(email, otp)
                    ).execute();
            if (!response.isSuccessful() || response.body() == null) {
                throw mapHttpResponse(response);
            }
            String body = response.body().string();
            org.json.JSONObject json = new org.json.JSONObject(body);
            return json.optString("grant_id", "");
        } catch (AppError appError) {
            throw appError;
        } catch (Exception exception) {
            throw ApiErrorMapper.map(exception);
        }
    }

    public List<InvitationDto> available(
            String email,
            String grantId
    ) throws AppError {
        try {
            Response<List<InvitationDto>> response =
                    api.availableInvitations(email, grantId).execute();
            if (!response.isSuccessful() || response.body() == null) {
                throw mapHttpResponse(response);
            }
            return response.body();
        } catch (AppError appError) {
            throw appError;
        } catch (Exception exception) {
            throw ApiErrorMapper.map(exception);
        }
    }

    public List<InvitationDto> mine() throws AppError {
        try {
            Response<List<InvitationDto>> response =
                    api.mineInvitations().execute();
            if (!response.isSuccessful() || response.body() == null) {
                throw mapHttpResponse(response);
            }
            return response.body();
        } catch (AppError appError) {
            throw appError;
        } catch (Exception exception) {
            throw ApiErrorMapper.map(exception);
        }
    }

    public void accept(
            String invitationId,
            String email,
            String password,
            String confirmPassword
    ) throws AppError {
        accept(invitationId, email, password, confirmPassword, null);
    }

    public void accept(
            String invitationId,
            String email,
            String password,
            String confirmPassword,
            String grantId
    ) throws AppError {
        try {
            Response<okhttp3.ResponseBody> response =
                    api.acceptInvitation(
                            invitationId,
                            new InvitationAcceptRequest(
                                    email,
                                    password,
                                    confirmPassword,
                                    grantId
                            )
                    ).execute();
            if (!response.isSuccessful()) {
                throw mapHttpResponse(response);
            }
        } catch (AppError appError) {
            throw appError;
        } catch (Exception exception) {
            throw ApiErrorMapper.map(exception);
        }
    }

    private AppError mapHttpResponse(Response<?> response) {
        int code = response.code();
        if (code == 401) {
            return new AppError(
                    AppError.Kind.UNAUTHORIZED,
                    "Sesi undangan tidak valid."
            );
        }
        if (code == 403) {
            return new AppError(
                    AppError.Kind.UNAUTHORIZED,
                    "Kewenangan undangan ditolak."
            );
        }
        if (code == 429) {
            return new AppError(
                    AppError.Kind.SERVER,
                    "Terlalu sering mengirim undangan."
            );
        }
        if (code == 422) {
            return new AppError(
                    AppError.Kind.VALIDATION,
                    "Data undangan tidak valid."
            );
        }
        if (code == 503) {
            return new AppError(
                    AppError.Kind.SERVER,
                    "Layanan email belum tersedia."
            );
        }
        if (code >= 500) {
            return new AppError(
                    AppError.Kind.SERVER,
                    "Server FormyJob sedang tidak tersedia."
            );
        }
        return new AppError(
                AppError.Kind.UNKNOWN,
                "Permintaan undangan tidak dapat diproses."
        );
    }
}
