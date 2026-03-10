import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";


const MapView = () => {
  return (
    <div className="w-full h-[500px] rounded-lg overflow-hidden">
      <MapContainer
        center={[17.3850, 78.4867]}
        zoom={13}
        className="h-full w-full"
      >
        <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
        <Marker position={[17.3850, 78.4867]}>
          <Popup>Flood Sensor Location</Popup>
        </Marker>
      </MapContainer>
    </div>
  );
};


export default MapView;
