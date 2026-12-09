package id.mfahmifauzy.formyjob;

import org.junit.Test;

import id.mfahmifauzy.formyjob.core.common.LoginInputValidator;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertNull;

public class LoginInputValidatorTest {
    @Test
    public void registrationPasswordAndOtpValidation() {
        assertEquals("Password minimal 12 karakter.",
                LoginInputValidator.validateRegistrationPassword("short"));
        assertEquals("Konfirmasi password tidak sama.",
                LoginInputValidator.validatePasswordConfirmation(
                        "Tuntas-password",
                        "Different-password"
                ));
        assertEquals("Kode OTP harus berupa 6-10 digit.",
                LoginInputValidator.validateOtp("123"));
        assertNull(LoginInputValidator.validateRegistrationPassword(
                "Tuntas-registration-password"
        ));
        assertNull(LoginInputValidator.validatePasswordConfirmation(
                "Tuntas-registration-password",
                "Tuntas-registration-password"
        ));
        assertNull(LoginInputValidator.validateOtp("12345678"));
    }
    @Test
    public void validEmailAndPasswordPass() {
        assertNull(LoginInputValidator.validateEmail("user@example.com"));
        assertNull(LoginInputValidator.validatePassword("password"));
    }

    @Test
    public void emptyAndMalformedValuesAreRejected() {
        assertEquals("Email wajib diisi.",
                LoginInputValidator.validateEmail(""));
        assertEquals("Format email tidak valid.",
                LoginInputValidator.validateEmail("not-an-email"));
        assertEquals("Password wajib diisi.",
                LoginInputValidator.validatePassword(""));
    }
}
