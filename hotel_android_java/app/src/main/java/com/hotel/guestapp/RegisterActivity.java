package com.hotel.guestapp;

import android.content.Intent;
import android.os.Bundle;
import android.widget.Button;
import android.widget.Toast;
import androidx.appcompat.app.AppCompatActivity;
import com.google.android.material.textfield.TextInputEditText;
import com.hotel.guestapp.models.RegisterRequest;
import com.hotel.guestapp.models.RegisterResponse;
import com.hotel.guestapp.network.RetrofitClient;
import retrofit2.Call;
import retrofit2.Callback;
import retrofit2.Response;

public class RegisterActivity extends AppCompatActivity {

    private TextInputEditText etName, etEmail, etPhone, etIdCard, etPassword;
    private Button btnRegister;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_register);

        etName = findViewById(R.id.etRegName);
        etEmail = findViewById(R.id.etRegEmail);
        etPhone = findViewById(R.id.etRegPhone);
        etIdCard = findViewById(R.id.etRegIdCard);
        etPassword = findViewById(R.id.etRegPassword);
        btnRegister = findViewById(R.id.btnRegister);

        btnRegister.setOnClickListener(v -> {
            String name = etName.getText().toString().trim();
            String email = etEmail.getText().toString().trim();
            String phone = etPhone.getText().toString().trim();
            String idCard = etIdCard.getText().toString().trim();
            String password = etPassword.getText().toString().trim();

            if (name.isEmpty() || email.isEmpty() || phone.isEmpty() || idCard.isEmpty() || password.isEmpty()) {
                Toast.makeText(this, "يرجى ملء جميع الحقول", Toast.LENGTH_SHORT).show();
                return;
            }

            if (!android.util.Patterns.EMAIL_ADDRESS.matcher(email).matches()) {
                Toast.makeText(this, "يرجى إدخال بريد إلكتروني صحيح (مثال: name@mail.com)", Toast.LENGTH_LONG).show();
                return;
            }

            performRegister(name, email, phone, idCard, password);
        });
    }

    private void performRegister(String name, String email, String phone, String idCard, String password) {
        RegisterRequest request = new RegisterRequest(name, email, phone, password, idCard);
        RetrofitClient.getApiService().register(request).enqueue(new Callback<RegisterResponse>() {
            @Override
            public void onResponse(Call<RegisterResponse> call, Response<RegisterResponse> response) {
                if (response.isSuccessful() && response.body() != null) {
                    RegisterResponse res = response.body();
                    if (res.isSuccess()) {
                        Toast.makeText(RegisterActivity.this, res.getMessage(), Toast.LENGTH_LONG).show();
                        Intent intent = new Intent(RegisterActivity.this, OtpActivity.class);
                        intent.putExtra("CUSTOMER_ID", res.getCustomerId());
                        startActivity(intent);
                        finish();
                    } else {
                        Toast.makeText(RegisterActivity.this, res.getMessage(), Toast.LENGTH_SHORT).show();
                    }
                } else {
                    try {
                        String errorBody = response.errorBody() != null ? response.errorBody().string() : "";
                        org.json.JSONObject jsonObject = new org.json.JSONObject(errorBody);
                        String message = jsonObject.optString("message", "فشل إنشاء الحساب");
                        Toast.makeText(RegisterActivity.this, message, Toast.LENGTH_LONG).show();
                    } catch (Exception e) {
                        Toast.makeText(RegisterActivity.this, "فشل إنشاء الحساب", Toast.LENGTH_SHORT).show();
                    }
                }
            }

            @Override
            public void onFailure(Call<RegisterResponse> call, Throwable t) {
                Toast.makeText(RegisterActivity.this, "خطأ: " + t.getMessage(), Toast.LENGTH_SHORT).show();
            }
        });
    }
}
