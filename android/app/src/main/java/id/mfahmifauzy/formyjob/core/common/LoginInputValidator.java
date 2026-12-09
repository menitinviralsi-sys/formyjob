package id.mfahmifauzy.formyjob.core.common;

public final class LoginInputValidator {
    private LoginInputValidator() {}

    public static String validateEmail(String email) {
        if (email == null || email.trim().isEmpty()) {
            return "Email wajib diisi.";
        }
        if (!email.trim().matches("^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$")) {
            return "Format email tidak valid.";
        }
        return null;
    }

    public static String validatePassword(String password) {
        if (password == null || password.isEmpty()) {
            return "Password wajib diisi.";
        }
        return null;
    }

    public static String validateRegistrationPassword(String password) {
        if (password == null || password.isEmpty()) {
            return "Password wajib diisi.";
        }
        if (password.length() < 12) {
            return "Password minimal 12 karakter.";
        }
        return null;
    }

    public static String validatePasswordConfirmation(
            String password,
            String confirmPassword
    ) {
        if (confirmPassword == null || confirmPassword.isEmpty()) {
            return "Konfirmasi password wajib diisi.";
        }
        if (!password.equals(confirmPassword)) {
            return "Konfirmasi password tidak sama.";
        }
        return null;
    }

    public static String validateOtp(String otp) {
        if (otp == null || otp.trim().isEmpty()) {
            return "Kode OTP wajib diisi.";
        }
        if (!otp.trim().matches("^[0-9]{6,10}$")) {
            return "Kode OTP harus berupa 6-10 digit.";
        }
        return null;
    }
}
