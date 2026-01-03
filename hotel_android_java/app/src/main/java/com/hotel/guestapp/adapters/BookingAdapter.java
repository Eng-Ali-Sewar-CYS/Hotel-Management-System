package com.hotel.guestapp.adapters;

import android.view.LayoutInflater;
import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;
import androidx.annotation.NonNull;
import androidx.recyclerview.widget.RecyclerView;
import com.hotel.guestapp.R;
import com.hotel.guestapp.models.MyBookingsResponse;
import java.util.List;

public class BookingAdapter extends RecyclerView.Adapter<BookingAdapter.BookingViewHolder> {

    private List<MyBookingsResponse.Booking> bookingList;

    public BookingAdapter(List<MyBookingsResponse.Booking> bookingList) {
        this.bookingList = bookingList;
    }

    @NonNull
    @Override
    public BookingViewHolder onCreateViewHolder(@NonNull ViewGroup parent, int viewType) {
        View view = LayoutInflater.from(parent.getContext()).inflate(R.layout.item_booking, parent, false);
        return new BookingViewHolder(view);
    }

    @Override
    public void onBindViewHolder(@NonNull BookingViewHolder holder, int position) {
        MyBookingsResponse.Booking booking = bookingList.get(position);
        holder.tvNumber.setText(booking.getNumber());
        holder.tvStatus.setText(booking.getStatus());
        holder.tvRoom.setText("غرفة رقم: " + booking.getRoom());
        holder.tvCheckIn.setText(booking.getCheck_in());
        holder.tvCheckOut.setText(booking.getCheck_out());
        if (booking.getAmountDue() != null) {
            holder.tvPrice.setText(String.format("المتبقي: %.0f ريال", booking.getAmountDue()));
        } else {
            holder.tvPrice.setText(String.format("%.0f ريال", booking.getTotalPrice()));
        }

        // Show pay button if status is "confirmed" AND it's not fully paid
        boolean needsPayment = (booking.getAmountDue() != null && booking.getAmountDue() > 0);
        if ((booking.getStatus().equals("مؤكد") || booking.getStatus().contains("confirm")) && needsPayment) {
            holder.btnPay.setVisibility(View.VISIBLE);
            holder.btnPay.setOnClickListener(v -> {
                android.content.Context context = v.getContext();
                android.content.Intent intent = new android.content.Intent(context, com.hotel.guestapp.PaymentActivity.class);
                intent.putExtra("BOOKING_NUMBER", booking.getNumber());
                intent.putExtra("AMOUNT", booking.getAmountDue() != null ? booking.getAmountDue() : booking.getTotalPrice());
                if (context instanceof android.app.Activity) {
                    ((android.app.Activity) context).startActivityForResult(intent, 1001);
                } else {
                    context.startActivity(intent);
                }
            });
        } else {
            holder.btnPay.setVisibility(View.GONE);
        }

        // Simple status color logic
        if (booking.getStatus().contains("ملغي") || booking.getStatus().toLowerCase().contains("cancel")) {
            holder.tvStatus.setTextColor(android.graphics.Color.RED);
        } else {
            holder.tvStatus.setTextColor(android.graphics.Color.parseColor("#4CAF50"));
        }
    }

    @Override
    public int getItemCount() {
        return bookingList.size();
    }

    public static class BookingViewHolder extends RecyclerView.ViewHolder {
        TextView tvNumber, tvStatus, tvRoom, tvCheckIn, tvCheckOut, tvPrice;
        android.widget.Button btnPay;

        public BookingViewHolder(@NonNull View itemView) {
            super(itemView);
            tvNumber = itemView.findViewById(R.id.tvBookingNumber);
            tvStatus = itemView.findViewById(R.id.tvBookingStatus);
            tvRoom = itemView.findViewById(R.id.tvBookingRoom);
            tvCheckIn = itemView.findViewById(R.id.tvBookingIn);
            tvCheckOut = itemView.findViewById(R.id.tvBookingOut);
            tvPrice = itemView.findViewById(R.id.tvBookingPrice);
            btnPay = itemView.findViewById(R.id.btnPayBooking);
        }
    }
}
