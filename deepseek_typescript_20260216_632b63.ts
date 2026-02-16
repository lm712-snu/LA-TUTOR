// frontend/components/visualization-panel.tsx
import React, { useEffect, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import Plot from 'react-plotly.js'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Button } from '@/components/ui/button'
import { Maximize2, Minimize2, RotateCw } from 'lucide-react'

interface VisualizationPanelProps {
  visualizations: Array<{
    type: string
    data: any
    caption: string
  }>
}

const VisualizationPanel: React.FC<VisualizationPanelProps> = ({ visualizations }) => {
  const [expanded, setExpanded] = React.useState(false)
  const [activeTab, setActiveTab] = React.useState('0')

  if (!visualizations.length) return null

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      className="relative"
    >
      <Card className={cn(
        'overflow-hidden transition-all',
        expanded ? 'fixed inset-4 z-50' : ''
      )}>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>Visualization</CardTitle>
          <div className="flex gap-2">
            <Button
              variant="ghost"
              size="icon"
              onClick={() => setExpanded(!expanded)}
            >
              {expanded ? <Minimize2 className="h-4 w-4" /> : <Maximize2 className="h-4 w-4" />}
            </Button>
            <Button variant="ghost" size="icon">
              <RotateCw className="h-4 w-4" />
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          <Tabs value={activeTab} onValueChange={setActiveTab}>
            <TabsList className="mb-4">
              {visualizations.map((viz, index) => (
                <TabsTrigger key={index} value={String(index)}>
                  View {index + 1}
                </TabsTrigger>
              ))}
            </TabsList>
            
            {visualizations.map((viz, index) => (
              <TabsContent key={index} value={String(index)}>
                <div className="space-y-4">
                  <div className="bg-muted rounded-lg p-4">
                    {viz.type === 'plotly' && (
                      <Plot
                        data={JSON.parse(viz.data).data}
                        layout={{
                          ...JSON.parse(viz.data).layout,
                          width: expanded ? undefined : '100%',
                          height: expanded ? 600 : 400,
                        }}
                        config={{ responsive: true }}
                      />
                    )}
                  </div>
                  <p className="text-sm text-muted-foreground text-center">
                    {viz.caption}
                  </p>
                </div>
              </TabsContent>
            ))}
          </Tabs>
        </CardContent>
      </Card>
    </motion.div>
  )
}

export default VisualizationPanel