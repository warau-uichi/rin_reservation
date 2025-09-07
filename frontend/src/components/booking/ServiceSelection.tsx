import React from 'react';
import { ServiceList } from '../../api/model';

interface ServiceSelectionProps {
  services: ServiceList[];
  selectedService: ServiceList | null;
  onServiceSelect: (service: ServiceList) => void;
  loading?: boolean;
}

const ServiceSelection: React.FC<ServiceSelectionProps> = ({
  services,
  selectedService,
  onServiceSelect,
  loading = false
}) => {
  if (loading) {
    return (
      <div className="space-y-4">
        <h2 className="text-xl font-semibold text-gray-900">サービスを選択してください</h2>
        <div className="space-y-3">
          {[1, 2, 3].map((i) => (
            <div key={i} className="animate-pulse">
              <div className="bg-gray-200 rounded-lg h-24"></div>
            </div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <h2 className="text-xl font-semibold text-gray-900">サービスを選択してください</h2>
      <div className="space-y-3">
        {services.map((service) => (
          <div
            key={service.id}
            className={`
              border rounded-lg p-4 cursor-pointer transition-all duration-200
              ${selectedService?.id === service.id
                ? 'border-blue-500 bg-blue-50 ring-2 ring-blue-200'
                : 'border-gray-200 hover:border-gray-300 hover:bg-gray-50'
              }
            `}
            onClick={() => onServiceSelect(service)}
          >
            <div className="flex justify-between items-start">
              <div className="flex-1">
                <h3 className="text-lg font-medium text-gray-900">{service.name}</h3>
                <div className="flex items-center mt-2 space-x-4">
                  <span className="text-sm text-gray-500">
                    ⏱️ {service.duration}分
                  </span>
                  <span className="text-lg font-semibold text-gray-900">
                    ¥{parseFloat(service.price).toLocaleString()}
                  </span>
                </div>
              </div>
              {selectedService?.id === service.id && (
                <div className="ml-4">
                  <div className="w-6 h-6 bg-blue-500 rounded-full flex items-center justify-center">
                    <svg className="w-4 h-4 text-white" fill="currentColor" viewBox="0 0 20 20">
                      <path fillRule="evenodd" d="M16.707 5.293a1 1 0 010 1.414l-8 8a1 1 0 01-1.414 0l-4-4a1 1 0 011.414-1.414L8 12.586l7.293-7.293a1 1 0 011.414 0z" clipRule="evenodd" />
                    </svg>
                  </div>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default ServiceSelection;