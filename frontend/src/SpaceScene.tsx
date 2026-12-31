import { Canvas, useFrame, useLoader } from '@react-three/fiber'

import { useMemo, useRef } from 'react'
import {
  BufferGeometry,
  Float32BufferAttribute,
  Group,
  SRGBColorSpace,
  TextureLoader,
  Vector3,
} from 'three'

function Earth() {
  const globe = useRef<Group>(null)
  const loadedEarthTexture = useLoader(
    TextureLoader,
    '/textures/earth.jpg'
  )

  const earthTexture = useMemo(() => {
    const texture = loadedEarthTexture.clone()
    texture.colorSpace = SRGBColorSpace
    return texture
  }, [loadedEarthTexture])

  const locations = useMemo(() => [
    [40, -74], [51, 0], [35, 139], [19, 72],
    [-33, 151], [1, 103], [48, 2], [37, -122],
    [25, 55], [-23, -46], [30, 31], [28, 77],
  ], [])

  const nodes = useMemo(() => locations.map(([lat, lon]) => {
    const phi = (90 - lat) * Math.PI / 180
    const theta = (lon + 180) * Math.PI / 180
    const radius = 2.17

    return new Vector3(
      -radius * Math.sin(phi) * Math.cos(theta),
      radius * Math.cos(phi),
      radius * Math.sin(phi) * Math.sin(theta)
    )
  }), [locations])

  const networkGeometry = useMemo(() => {
    const connections = [
      [0, 1], [1, 2], [2, 3], [3, 4],
      [4, 5], [5, 6], [6, 7], [7, 0],
      [1, 6], [2, 5], [3, 8], [8, 9],
      [9, 10], [10, 11], [11, 3],
    ]

    const positions = connections.flatMap(([a, b]) => [
      ...nodes[a].toArray(),
      ...nodes[b].toArray(),
    ])

    const geometry = new BufferGeometry()
    geometry.setAttribute('position', new Float32BufferAttribute(positions, 3))
    return geometry
  }, [nodes])

  useFrame((_, delta) => {
    if (globe.current) globe.current.rotation.y += delta * 0.12
  })

  return (
    <group ref={globe}>
      <mesh>
        <sphereGeometry args={[2.15, 96, 96]} />
        <meshStandardMaterial map={earthTexture} roughness={0.85} metalness={0.05} />
      </mesh>

      <mesh>
        <sphereGeometry args={[2.17, 64, 64]} />
        <meshBasicMaterial color="#39a9ff" transparent opacity={0.16} wireframe />
      </mesh>

      <lineSegments geometry={networkGeometry}>
        <lineBasicMaterial color="#38baff" transparent opacity={0.75} />
      </lineSegments>

      {nodes.map((position, index) => (
        <mesh key={index} position={position}>
          <sphereGeometry args={[0.035, 12, 12]} />
          <meshBasicMaterial color="#8ceaff" toneMapped={false} />
        </mesh>
      ))}

      <mesh>
        <sphereGeometry args={[2.25, 64, 64]} />
        <meshBasicMaterial color="#168cff" transparent opacity={0.07} side={2} />
      </mesh>
    </group>
  )
}

export default function SpaceScene() {
  return (
    <Canvas camera={{ position: [0, 0, 7], fov: 45 }}>
      <ambientLight intensity={1.2} />
      <directionalLight position={[5, 4, 5]} intensity={3} color="#9bd8ff" />
      <pointLight position={[-4, -2, 2]} intensity={25} color="#087bff" />

      <Earth />
    </Canvas>
  )
}
