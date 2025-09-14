import React, { useState, useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { 
  useV1ServicesList,
  useV1ServicesAvailableStaffList,
  useV1BookingsAvailabilityMatrixRetrieve,
  useV1BookingsCreate,
  useV1BookingsRetrieve
} from '../../api/generated';
import { ServiceList, StaffList, Booking, BookingCreate } from '../../api/model';
import ServiceSelection from './ServiceSelection';
import StaffSelection from './StaffSelection';
import AvailabilityMatrix from './AvailabilityMatrix';
import BookingConfirmation from './BookingConfirmation';
import BookingCompletion from './BookingCompletion';
import ErrorDisplay from './ErrorDisplay';
import LoadingSpinner from './LoadingSpinner';

type BookingStep = 'service' | 'staff' | 'datetime' | 'confirmation' | 'completion';

interface TimeSlot {
  start_time: string;
  end_time: string;
  available: boolean;
  staff: StaffList[];
}

const BookingFlow: React.FC = () => {
  const navigate = useNavigate();
  const [searchParams, setSearchParams] = useSearchParams();
  
  // State management
  const [currentStep, setCurrentStep] = useState<BookingStep>('service');
  const [selectedService, setSelectedService] = useState<ServiceList | null>(null);
  const [selectedStaff, setSelectedStaff] = useState<StaffList | null>(null);
  const [selectedDate, setSelectedDate] = useState<string | null>(null);
  const [selectedTime, setSelectedTime] = useState<string | null>(null);
  const [notes, setNotes] = useState<string>('');
  const [completedBooking, setCompletedBooking] = useState<Booking | null>(null);

  // Date range for availability check (next 14 days)
  const startDate = new Date().toISOString().split('T')[0];
  const endDate = new Date(Date.now() + 14 * 24 * 60 * 60 * 1000).toISOString().split('T')[0];

  // API queries
  const { 
    data: servicesData, 
    isLoading: servicesLoading, 
    error: servicesError,
    refetch: refetchServices
  } = useV1ServicesList({
    page: 1
  });

  const { 
    data: availableStaffData, 
    isLoading: staffLoading, 
    error: staffError,
    refetch: refetchStaff
  } = useV1ServicesAvailableStaffList(
    {
      service_id: selectedService?.id || '',
    },
    {
      query: {
        enabled: !!selectedService?.id,
      }
    }
  );

  const { 
    data: availabilityData, 
    isLoading: availabilityLoading, 
    error: availabilityError,
    refetch: refetchAvailability
  } = useV1BookingsAvailabilityMatrixRetrieve(
    {
      service_id: selectedService?.id || '',
      start_date: startDate,
      end_date: endDate,
      staff_id: selectedStaff?.id,
    },
    {
      query: {
        enabled: !!selectedService?.id,
      }
    }
  );

  const createBookingMutation = useV1BookingsCreate();

  // If a completed booking id is provided via query param, fetch and show completion
  const completedId = searchParams.get('completed') || '';
  const { data: completedFromFetch } = useV1BookingsRetrieve(
    completedId,
    { query: { enabled: !!completedId } }
  );

  useEffect(() => {
    if (completedFromFetch) {
      setCompletedBooking(completedFromFetch as unknown as Booking);
      setCurrentStep('completion');
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [completedFromFetch]);

  // Reset dependent selections when service changes
  useEffect(() => {
    if (selectedService) {
      setSelectedStaff(null);
      setSelectedDate(null);
      setSelectedTime(null);
    }
  }, [selectedService]);

  // Handlers
  const handleServiceSelect = (service: ServiceList) => {
    setSelectedService(service);
    setCurrentStep('staff');
  };

  const handleStaffSelect = (staff: StaffList | null) => {
    setSelectedStaff(staff);
    setCurrentStep('datetime');
  };

  const handleTimeSlotSelect = (date: string, time: string, slot: TimeSlot) => {
    setSelectedDate(date);
    setSelectedTime(time);
    setCurrentStep('confirmation');
  };

  const handleConfirmBooking = async () => {
    if (!selectedService || !selectedDate || !selectedTime) return;

    const bookingData: BookingCreate = {
      service_id: selectedService.id,
      staff_id: selectedStaff?.id || null,
      start_time: `${selectedDate}T${selectedTime}:00`,
      booking_source: 'line',
      notes: notes.trim() || undefined,
    };

    try {
      const result = await createBookingMutation.mutateAsync({ data: bookingData });
      const created: any = result as any;
      setCompletedBooking(created as Booking);
      setCurrentStep('completion');
      if (created && created.id) {
        setSearchParams({ completed: created.id });
      }
    } catch (error) {
      console.error('Booking creation failed:', error);
      // Handle error (show toast, etc.)
    }
  };

  const handleBackToStep = (step: BookingStep) => {
    setCurrentStep(step);
  };

  const handleNewBooking = () => {
    // Reset all state
    setCurrentStep('service');
    setSelectedService(null);
    setSelectedStaff(null);
    setSelectedDate(null);
    setSelectedTime(null);
    setNotes('');
    setCompletedBooking(null);
  };

  const handleViewBookings = () => {
    navigate('/bookings');
  };

  // Progress indicator
  const steps = [
    { key: 'service', label: 'サービス選択' },
    { key: 'staff', label: 'スタッフ選択' },
    { key: 'datetime', label: '日時選択' },
    { key: 'confirmation', label: '確認' },
    { key: 'completion', label: '完了' },
  ];

  const currentStepIndex = steps.findIndex(step => step.key === currentStep);

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Progress Indicator */}
      {currentStep !== 'completion' && (
        <div className="bg-white rounded-lg p-4 shadow-sm">
          <div className="flex items-center justify-between">
            {steps.slice(0, -1).map((step, index) => (
              <React.Fragment key={step.key}>
                <div className="flex items-center">
                  <div
                    className={`
                      w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium
                      ${index <= currentStepIndex
                        ? 'bg-blue-500 text-white'
                        : 'bg-gray-200 text-gray-500'
                      }
                    `}
                  >
                    {index + 1}
                  </div>
                  <span
                    className={`
                      ml-2 text-sm font-medium
                      ${index <= currentStepIndex ? 'text-gray-900' : 'text-gray-500'}
                    `}
                  >
                    {step.label}
                  </span>
                </div>
                {index < steps.length - 2 && (
                  <div
                    className={`
                      flex-1 h-0.5 mx-4
                      ${index < currentStepIndex ? 'bg-blue-500' : 'bg-gray-200'}
                    `}
                  />
                )}
              </React.Fragment>
            ))}
          </div>
        </div>
      )}

      {/* Step Content */}
      <div className="bg-white rounded-lg p-6 shadow-sm">
        {currentStep === 'service' && (
          <>
            {servicesError ? (
              <ErrorDisplay
                title="サービス情報の取得に失敗しました"
                message="サービス一覧を取得できませんでした。ネットワーク接続を確認して再試行してください。"
                onRetry={() => refetchServices()}
              />
            ) : (
              <ServiceSelection
                services={servicesData?.results || []}
                selectedService={selectedService}
                onServiceSelect={handleServiceSelect}
                loading={servicesLoading}
              />
            )}
          </>
        )}

        {currentStep === 'staff' && selectedService && (
          <div className="space-y-6">
            {staffError ? (
              <ErrorDisplay
                title="スタッフ情報の取得に失敗しました"
                message="対応可能なスタッフ情報を取得できませんでした。再試行してください。"
                onRetry={() => refetchStaff()}
              />
            ) : (
              <StaffSelection
                staff={availableStaffData || []}
                selectedStaff={selectedStaff}
                onStaffSelect={handleStaffSelect}
                loading={staffLoading}
                optional={true}
              />
            )}
            <div className="flex justify-start">
              <button
                onClick={() => handleBackToStep('service')}
                className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
              >
                ← サービス選択に戻る
              </button>
            </div>
          </div>
        )}

        {currentStep === 'datetime' && selectedService && (
          <div className="space-y-6">
            {availabilityError ? (
              <ErrorDisplay
                title="空き状況の取得に失敗しました"
                message="予約可能な時間の情報を取得できませんでした。再試行してください。"
                onRetry={() => refetchAvailability()}
              />
            ) : availabilityLoading ? (
              <div className="space-y-4">
                <h2 className="text-xl font-semibold text-gray-900">日時を選択してください</h2>
                <div className="flex items-center justify-center py-12">
                  <LoadingSpinner size="lg" />
                  <span className="ml-3 text-gray-600">空き状況を確認しています...</span>
                </div>
              </div>
            ) : availabilityData ? (
              <AvailabilityMatrix
                service={selectedService}
                matrix={availabilityData.matrix as { [date: string]: { [time: string]: TimeSlot } }}
                selectedDate={selectedDate}
                selectedTime={selectedTime}
                onTimeSlotSelect={handleTimeSlotSelect}
                loading={availabilityLoading}
                slotDuration={availabilityData.slot_duration}
              />
            ) : (
              <div className="text-center py-8">
                <p className="text-gray-500">空き状況を読み込んでいます...</p>
              </div>
            )}
            <div className="flex justify-start">
              <button
                onClick={() => handleBackToStep('staff')}
                className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
              >
                ← スタッフ選択に戻る
              </button>
            </div>
          </div>
        )}

        {currentStep === 'confirmation' && selectedService && selectedDate && selectedTime && (
          <BookingConfirmation
            service={selectedService}
            selectedStaff={selectedStaff}
            selectedDate={selectedDate}
            selectedTime={selectedTime}
            duration={selectedService.duration}
            notes={notes}
            onNotesChange={setNotes}
            onConfirm={handleConfirmBooking}
            onCancel={() => handleBackToStep('datetime')}
            loading={createBookingMutation.isPending}
          />
        )}

        {currentStep === 'completion' && completedBooking && (
          <BookingCompletion
            booking={completedBooking}
            onNewBooking={handleNewBooking}
            onViewBookings={handleViewBookings}
          />
        )}
      </div>

      {/* Error Display */}
      {createBookingMutation.isError && (
        <ErrorDisplay
          title="予約の作成に失敗しました"
          message="申し訳ございませんが、予約の作成中にエラーが発生しました。もう一度お試しください。"
          onRetry={() => createBookingMutation.reset()}
        />
      )}
    </div>
  );
};

export default BookingFlow;
